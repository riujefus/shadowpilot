import asyncio
import os
from typing import Dict, Optional, List
from urllib.parse import urlparse, urlunparse
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}
        self.pages: Dict[str, Page] = {}
        self._context_engines: Dict[str, str] = {}
        self._lock = asyncio.Lock()
        self._last_navigation_error: Optional[str] = None

    @staticmethod
    def _is_social_host(hostname: str) -> bool:
        host = (hostname or "").lower()
        return any(
            token in host
            for token in [
                "facebook.com",
                "instagram.com",
                "tiktok.com",
            ]
        )

    @staticmethod
    def _looks_like_auth_or_challenge(url: str) -> bool:
        lowered = (url or "").lower()
        markers = [
            "/login",
            "checkpoint",
            "two_factor",
            "two-step",
            "challenge",
            "security",
            "consent",
            "verify",
        ]
        return any(marker in lowered for marker in markers)

    async def _ensure_browser(self):
        """Ensure Playwright and browser are initialized."""
        if settings.BROWSER_PERSISTENT_CONTEXT:
            # Persistent context mode manages browser instances per worker context.
            if self.playwright is None:
                self.playwright = await async_playwright().start()
            return

        if self.playwright is None:
            self.playwright = await async_playwright().start()
        if self.browser is None or not self.browser.is_connected():
            preferred = (settings.BROWSER_ENGINE or "chromium").strip().lower()
            launch_order = [preferred] + [e for e in ["firefox", "chromium", "webkit"] if e != preferred]

            last_error = None
            for engine in launch_order:
                try:
                    if engine == "firefox":
                        self.browser = await self.playwright.firefox.launch(
                            headless=settings.BROWSER_HEADLESS,
                            firefox_user_prefs={
                                # Bypass local DNS resolvers that return NXDOMAIN for Meta domains.
                                "network.trr.mode": 3,
                                "network.trr.uri": "https://1.1.1.1/dns-query",
                                "network.trr.bootstrapAddress": "1.1.1.1",
                            },
                        )
                    elif engine == "webkit":
                        self.browser = await self.playwright.webkit.launch(
                            headless=settings.BROWSER_HEADLESS
                        )
                    else:
                        self.browser = await self.playwright.chromium.launch(
                            headless=settings.BROWSER_HEADLESS,
                            args=[]
                        )
                    logger.info(f"Browser started with engine: {engine}")
                    break
                except Exception as e:
                    last_error = e
                    logger.warning(f"Failed to launch browser engine '{engine}': {e}")

            if self.browser is None:
                raise RuntimeError(f"Failed to launch any browser engine: {last_error}")

            # Browser restart invalidates old contexts/pages.
            self.contexts.clear()
            self.pages.clear()

    async def _create_context_locked(self, worker_id: str) -> BrowserContext:
        preferred = (settings.BROWSER_ENGINE or "chromium").strip().lower()

        if settings.BROWSER_PERSISTENT_CONTEXT:
            if self.playwright is None:
                self.playwright = await async_playwright().start()

            profile_dir = os.path.join(settings.BROWSER_PROFILE_DIR, worker_id)
            os.makedirs(profile_dir, exist_ok=True)

            launch_order = [preferred] + [e for e in ["chromium", "firefox", "webkit"] if e != preferred]
            last_error = None
            for engine in launch_order:
                try:
                    if engine == "chromium":
                        channel = (settings.BROWSER_CHROME_CHANNEL or "").strip() or None
                        context = await self.playwright.chromium.launch_persistent_context(
                            user_data_dir=profile_dir,
                            headless=settings.BROWSER_HEADLESS,
                            channel=channel,
                            ignore_default_args=["--enable-automation"],
                            viewport={"width": 1920, "height": 1080},
                            locale=settings.BROWSER_LOCALE,
                            timezone_id=settings.BROWSER_TIMEZONE_ID,
                            ignore_https_errors=True,
                            args=[],
                        )
                    elif engine == "firefox":
                        context = await self.playwright.firefox.launch_persistent_context(
                            user_data_dir=profile_dir,
                            headless=settings.BROWSER_HEADLESS,
                            viewport={"width": 1920, "height": 1080},
                            locale=settings.BROWSER_LOCALE,
                            timezone_id=settings.BROWSER_TIMEZONE_ID,
                            ignore_https_errors=True,
                        )
                    else:
                        context = await self.playwright.webkit.launch_persistent_context(
                            user_data_dir=profile_dir,
                            headless=settings.BROWSER_HEADLESS,
                            viewport={"width": 1920, "height": 1080},
                            locale=settings.BROWSER_LOCALE,
                            timezone_id=settings.BROWSER_TIMEZONE_ID,
                            ignore_https_errors=True,
                        )

                    self.contexts[worker_id] = context
                    self._context_engines[worker_id] = engine
                    logger.info(f"Created persistent context for worker {worker_id} with engine {engine}")
                    return context
                except Exception as e:
                    last_error = e
                    logger.warning(f"Failed to create persistent context with engine '{engine}': {e}")

            raise RuntimeError(f"Failed to create persistent context: {last_error}")

        await self._ensure_browser()
        context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            locale=settings.BROWSER_LOCALE,
            timezone_id=settings.BROWSER_TIMEZONE_ID,
            ignore_https_errors=True,
        )
        self.contexts[worker_id] = context
        self._context_engines[worker_id] = preferred
        logger.info(f"Created context for worker {worker_id}")
        return context
    
    async def start(self):
        """Initialize browser"""
        async with self._lock:
            await self._ensure_browser()
    
    async def stop(self):
        """Stop browser and cleanup"""
        async with self._lock:
            for page in self.pages.values():
                await page.close()
            self.pages.clear()
            
            for context in self.contexts.values():
                await context.close()
            self.contexts.clear()
            self._context_engines.clear()
            
            if self.browser:
                await self.browser.close()
                self.browser = None
            
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
            
            logger.info("Browser stopped")
    
    async def create_context(self, worker_id: str) -> BrowserContext:
        """Create a new browser context for a worker"""
        async with self._lock:
            if worker_id in self.contexts:
                return self.contexts[worker_id]
            return await self._create_context_locked(worker_id)
    
    async def get_page(self, worker_id: str, url: Optional[str] = None) -> Page:
        """Get or create a page for a worker"""
        async with self._lock:
            if worker_id in self.pages:
                page = self.pages[worker_id]
                if page.is_closed():
                    del self.pages[worker_id]
                    page = None
            else:
                page = None

            if page is None:
                context = self.contexts.get(worker_id)
                if context is None:
                    context = await self._create_context_locked(worker_id)
                existing_pages = context.pages
                if existing_pages:
                    page = existing_pages[0]
                    for extra_page in existing_pages[1:]:
                        try:
                            await extra_page.close()
                        except Exception:
                            pass
                else:
                    page = await context.new_page()
                self.pages[worker_id] = page
                logger.info(f"Created page for worker {worker_id}")

        if url:
            await page.goto(url, timeout=settings.BROWSER_TIMEOUT)

        return page
    
    async def close_page(self, worker_id: str):
        """Close a worker's page"""
        async with self._lock:
            if worker_id in self.pages:
                await self.pages[worker_id].close()
                del self.pages[worker_id]
    
    async def close_context(self, worker_id: str):
        """Close a worker's context"""
        async with self._lock:
            if worker_id in self.pages:
                await self.pages[worker_id].close()
                del self.pages[worker_id]
            if worker_id in self.contexts:
                await self.contexts[worker_id].close()
                del self.contexts[worker_id]
            if worker_id in self._context_engines:
                del self._context_engines[worker_id]

    async def screenshot(self, worker_id: str, path: str) -> bool:
        """Take screenshot of worker's page"""
        try:
            page = await self.get_page(worker_id)
            await page.screenshot(path=path, full_page=False)
            return True
        except Exception as e:
            logger.error(f"Screenshot failed for worker {worker_id}: {e}")
            return False
    
    async def navigate(self, worker_id: str, url: str) -> bool:
        """Navigate to URL"""
        self._last_navigation_error = None
        try:
            page = await self.get_page(worker_id)
            timeout_ms = max(settings.BROWSER_TIMEOUT, 90000)

            candidates = [url]
            parsed = urlparse(url)
            hostname = parsed.hostname or ""

            def _build_url_with_host(new_host: str) -> str:
                netloc = new_host
                if parsed.port:
                    netloc = f"{new_host}:{parsed.port}"
                return urlunparse(parsed._replace(netloc=netloc))

            if hostname in {"facebook.com", "www.facebook.com", "web.facebook.com"}:
                candidates.insert(0, _build_url_with_host("m.facebook.com"))
                candidates.insert(1, _build_url_with_host("mbasic.facebook.com"))

            labels = [label for label in hostname.split(".") if label]
            if hostname and len(labels) == 2 and not hostname.startswith("www.") and hostname not in {"facebook.com"}:
                candidates.append(_build_url_with_host(f"www.{hostname}"))

            ordered = []
            seen = set()
            for candidate in candidates:
                if candidate not in seen:
                    seen.add(candidate)
                    ordered.append(candidate)
            candidates = ordered

            for target in candidates:
                try:
                    try:
                        await page.goto(target, timeout=timeout_ms, wait_until="domcontentloaded")
                    except Exception:
                        await page.goto(target, timeout=timeout_ms, wait_until="commit")
                    return True
                except Exception as nav_error:
                    self._last_navigation_error = str(nav_error)
                    logger.warning(f"Navigation attempt failed for {target}: {nav_error}")
        except Exception as e:
            self._last_navigation_error = str(e)
            logger.error(f"Navigation failed for worker {worker_id}: {e}")
            # Recovery path: if browser/page was closed externally, recreate and retry once.
            try:
                await self.close_context(worker_id)
                page = await self.get_page(worker_id)
                timeout_ms = max(settings.BROWSER_TIMEOUT, 90000)
                await page.goto(url, timeout=timeout_ms, wait_until="commit")
                return True
            except Exception as retry_error:
                self._last_navigation_error = str(retry_error)
                logger.error(f"Navigation retry failed for worker {worker_id}: {retry_error}")
        return False

    def get_last_navigation_error(self) -> Optional[str]:
        return self._last_navigation_error
    
    async def click(self, worker_id: str, selector: str) -> bool:
        """Click element"""
        try:
            page = await self.get_page(worker_id)
            if settings.SOCIAL_SAFE_MODE:
                parsed = urlparse(page.url)
                if self._is_social_host(parsed.hostname or "") and self._looks_like_auth_or_challenge(page.url):
                    self._last_navigation_error = (
                        "Social Safe Mode: aksi otomatis diblokir di halaman login/challenge. "
                        "Lanjutkan verifikasi secara manual."
                    )
                    return False
                await page.wait_for_timeout(max(settings.SOCIAL_ACTION_DELAY_MS, 0))
            await page.click(selector, timeout=settings.BROWSER_TIMEOUT)
            return True
        except Exception as e:
            logger.error(f"Click failed for worker {worker_id}: {e}")
            return False
    
    async def type_text(self, worker_id: str, selector: str, text: str) -> bool:
        """Type text into element"""
        try:
            page = await self.get_page(worker_id)
            if settings.SOCIAL_SAFE_MODE:
                parsed = urlparse(page.url)
                if self._is_social_host(parsed.hostname or "") and self._looks_like_auth_or_challenge(page.url):
                    self._last_navigation_error = (
                        "Social Safe Mode: input otomatis diblokir di halaman login/challenge. "
                        "Lanjutkan verifikasi secara manual."
                    )
                    return False
                await page.wait_for_timeout(max(settings.SOCIAL_ACTION_DELAY_MS, 0))
            await page.fill(selector, text)
            return True
        except Exception as e:
            logger.error(f"Type failed for worker {worker_id}: {e}")
            return False
    
    async def get_text(self, worker_id: str, selector: str) -> Optional[str]:
        """Get text from element"""
        try:
            page = await self.get_page(worker_id)
            element = await page.query_selector(selector)
            if element:
                return await element.text_content()
            return None
        except Exception as e:
            logger.error(f"Get text failed for worker {worker_id}: {e}")
            return None
    
    async def evaluate(self, worker_id: str, script: str):
        """Execute JavaScript in page"""
        try:
            page = await self.get_page(worker_id)
            return await page.evaluate(script)
        except Exception as e:
            logger.error(f"Evaluate failed for worker {worker_id}: {e}")
            return None


# Global browser manager instance
browser_manager = BrowserManager()
