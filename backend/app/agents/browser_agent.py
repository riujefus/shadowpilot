import json
from typing import Dict, Optional, List
from app.services.browser_manager import browser_manager
from app.services.ollama_service import ollama_service
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class BrowserAgent:
    def __init__(self):
        self.model = settings.REASONING_MODEL
    
    async def navigate_to(self, worker_id: str, url: str) -> Dict:
        """Navigate to a URL"""
        try:
            success = await browser_manager.navigate(worker_id, url)
            
            return {
                "action": "navigate",
                "url": url,
                "success": success,
                "worker_id": worker_id
            }
        
        except Exception as e:
            logger.error(f"Navigation error: {e}")
            return {"error": str(e)}
    
    async def click_element(self, worker_id: str, selector: str) -> Dict:
        """Click an element"""
        try:
            success = await browser_manager.click(worker_id, selector)
            
            return {
                "action": "click",
                "selector": selector,
                "success": success,
                "worker_id": worker_id
            }
        
        except Exception as e:
            logger.error(f"Click error: {e}")
            return {"error": str(e)}
    
    async def type_text(self, worker_id: str, selector: str, text: str) -> Dict:
        """Type text into an element"""
        try:
            success = await browser_manager.type_text(worker_id, selector, text)
            
            return {
                "action": "type",
                "selector": selector,
                "text": text,
                "success": success,
                "worker_id": worker_id
            }
        
        except Exception as e:
            logger.error(f"Type error: {e}")
            return {"error": str(e)}
    
    async def get_page_content(self, worker_id: str) -> Dict:
        """Get page content"""
        try:
            page = await browser_manager.get_page(worker_id)
            
            # Get page title
            title = await page.title()
            
            # Get page URL
            url = page.url
            
            # Get page text
            text = await page.inner_text("body")
            
            return {
                "title": title,
                "url": url,
                "text": text[:5000],  # Limit text length
                "worker_id": worker_id
            }
        
        except Exception as e:
            logger.error(f"Get content error: {e}")
            return {"error": str(e)}
    
    async def execute_javascript(self, worker_id: str, script: str) -> Dict:
        """Execute JavaScript"""
        try:
            result = await browser_manager.evaluate(worker_id, script)
            
            return {
                "action": "execute_script",
                "script": script,
                "result": result,
                "worker_id": worker_id
            }
        
        except Exception as e:
            logger.error(f"Script execution error: {e}")
            return {"error": str(e)}
    
    async def plan_actions(self, goal: str, current_state: Dict) -> List[Dict]:
        """Plan browser actions to achieve a goal"""
        try:
            prompt = f"""Given the current state of a webpage and a goal, plan a sequence of browser actions.

Current State:
{json.dumps(current_state, indent=2)}

Goal: {goal}

Available actions:
- navigate: Go to a URL
- click: Click an element (provide selector)
- type: Type text into an element (provide selector and text)
- wait: Wait for a condition
- screenshot: Take a screenshot

Return a JSON array of action objects:
[
  {{"action": "navigate", "url": "..."}},
  {{"action": "click", "selector": "..."}},
  {{"action": "type", "selector": "...", "text": "..."}}
]"""
            
            response = await ollama_service.reasoning(
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    actions = json.loads(response)
                    return actions if isinstance(actions, list) else []
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse action plan: {response}")
                    return []
            
            return []
        
        except Exception as e:
            logger.error(f"Action planning error: {e}")
            return []
    
    async def execute_action_plan(self, worker_id: str, actions: List[Dict]) -> List[Dict]:
        """Execute a sequence of actions"""
        results = []
        
        for action in actions:
            action_type = action.get("action")
            
            if action_type == "navigate":
                result = await self.navigate_to(worker_id, action.get("url", ""))
            
            elif action_type == "click":
                result = await self.click_element(worker_id, action.get("selector", ""))
            
            elif action_type == "type":
                result = await self.type_text(
                    worker_id,
                    action.get("selector", ""),
                    action.get("text", "")
                )
            
            elif action_type == "wait":
                import asyncio
                await asyncio.sleep(action.get("duration", 1))
                result = {"action": "wait", "success": True}
            
            else:
                result = {"error": f"Unknown action: {action_type}"}
            
            results.append(result)
            
            # Stop if action failed
            if not result.get("success", True):
                break
        
        return results
    
    async def smart_interact(self, worker_id: str, goal: str) -> Dict:
        """Smart interaction: plan and execute actions"""
        try:
            # Get current state
            current_state = await self.get_page_content(worker_id)
            
            # Plan actions
            actions = await self.plan_actions(goal, current_state)
            
            if not actions:
                return {"error": "No actions planned"}
            
            # Execute actions
            results = await self.execute_action_plan(worker_id, actions)
            
            return {
                "goal": goal,
                "actions_planned": len(actions),
                "actions_executed": len(results),
                "results": results
            }
        
        except Exception as e:
            logger.error(f"Smart interact error: {e}")
            return {"error": str(e)}


# Global browser agent instance
browser_agent = BrowserAgent()
