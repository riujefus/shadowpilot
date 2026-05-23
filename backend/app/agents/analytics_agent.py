from typing import Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.models.activity import Activity
from app.models.screenshot import Screenshot
from app.models.metric import Metric
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)


class AnalyticsAgent:
    def __init__(self):
        self.content_categories = [
            "travel", "fashion", "gaming", "education", 
            "humor", "lifestyle", "technology", "food",
            "sports", "music", "art", "news"
        ]
        
        self.moods = [
            "happy", "casual", "sarcastic", "promotional",
            "romantic", "serious", "excited", "thoughtful"
        ]
    
    async def analyze_engagement_patterns(self, db: AsyncSession, worker_id: str,
                                        hours: int = 24) -> Dict:
        """Analyze engagement patterns for a worker"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Get activities
        result = await db.execute(
            select(Activity).where(
                Activity.worker_id == worker_id,
                Activity.timestamp >= since
            ).order_by(Activity.timestamp)
        )
        activities = result.scalars().all()
        
        # Calculate patterns
        hourly_activity = {}
        for activity in activities:
            hour = activity.timestamp.hour if activity.timestamp else 0
            hourly_activity[hour] = hourly_activity.get(hour, 0) + 1
        
        # Peak hours
        peak_hours = sorted(hourly_activity.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "worker_id": worker_id,
            "total_activities": len(activities),
            "hourly_distribution": hourly_activity,
            "peak_hours": [{"hour": h, "count": c} for h, c in peak_hours],
            "most_common_actions": self._get_most_common(activities, "action"),
            "success_rate": self._calculate_success_rate(activities)
        }
    
    async def analyze_content_categories(self, db: AsyncSession, worker_id: str,
                                       hours: int = 24) -> Dict:
        """Analyze content categories from screenshots"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Get screenshots with AI summaries
        result = await db.execute(
            select(Screenshot).where(
                Screenshot.worker_id == worker_id,
                Screenshot.timestamp >= since,
                Screenshot.ai_summary.isnot(None)
            ).order_by(desc(Screenshot.timestamp))
        )
        screenshots = result.scalars().all()
        
        # Analyze summaries for categories
        category_counts = {cat: 0 for cat in self.content_categories}
        
        for screenshot in screenshots:
            if screenshot.ai_summary:
                categories = self._extract_categories(screenshot.ai_summary)
                for cat in categories:
                    if cat in category_counts:
                        category_counts[cat] += 1
        
        return {
            "worker_id": worker_id,
            "analyzed_screenshots": len(screenshots),
            "category_distribution": category_counts,
            "top_categories": sorted(
                category_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }
    
    async def analyze_mood_patterns(self, db: AsyncSession, worker_id: str,
                                   hours: int = 24) -> Dict:
        """Analyze mood patterns from content"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(Screenshot).where(
                Screenshot.worker_id == worker_id,
                Screenshot.timestamp >= since,
                Screenshot.ai_summary.isnot(None)
            ).order_by(desc(Screenshot.timestamp))
        )
        screenshots = result.scalars().all()
        
        mood_counts = {mood: 0 for mood in self.moods}
        
        for screenshot in screenshots:
            if screenshot.ai_summary:
                moods = self._extract_moods(screenshot.ai_summary)
                for mood in moods:
                    if mood in mood_counts:
                        mood_counts[mood] += 1
        
        return {
            "worker_id": worker_id,
            "analyzed_screenshots": len(screenshots),
            "mood_distribution": mood_counts,
            "dominant_mood": max(mood_counts.items(), key=lambda x: x[1])[0] if mood_counts else "neutral"
        }
    
    async def generate_interaction_timeline(self, db: AsyncSession, worker_id: str,
                                          hours: int = 24) -> List[Dict]:
        """Generate interaction timeline"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(Activity).where(
                Activity.worker_id == worker_id,
                Activity.timestamp >= since
            ).order_by(Activity.timestamp)
        )
        activities = result.scalars().all()
        
        timeline = []
        for activity in activities:
            timeline.append({
                "timestamp": activity.timestamp.isoformat() if activity.timestamp else None,
                "action": activity.action,
                "result": activity.result,
                "platform": activity.platform
            })
        
        return timeline
    
    async def calculate_relationship_heatmap(self, db: AsyncSession, worker_id: str,
                                           hours: int = 168) -> Dict:  # 7 days
        """Calculate interaction frequency heatmap"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(Activity).where(
                Activity.worker_id == worker_id,
                Activity.timestamp >= since
            )
        )
        activities = result.scalars().all()
        
        # Group by day of week and hour
        heatmap = {}
        for activity in activities:
            if activity.timestamp:
                day = activity.timestamp.strftime("%A")
                hour = activity.timestamp.hour
                key = f"{day}-{hour}"
                heatmap[key] = heatmap.get(key, 0) + 1
        
        return {
            "worker_id": worker_id,
            "heatmap": heatmap,
            "total_interactions": len(activities)
        }
    
    async def generate_interest_radar(self, db: AsyncSession, worker_id: str,
                                    hours: int = 168) -> Dict:
        """Generate interest radar chart data"""
        # Combine content categories and mood patterns
        categories = await self.analyze_content_categories(db, worker_id, hours)
        moods = await self.analyze_mood_patterns(db, worker_id, hours)
        
        # Normalize values to 0-100 scale
        max_cat = max(categories["category_distribution"].values()) if categories["category_distribution"] else 1
        max_mood = max(moods["mood_distribution"].values()) if moods["mood_distribution"] else 1
        
        radar_data = {}
        
        for cat, count in categories["category_distribution"].items():
            radar_data[f"content_{cat}"] = (count / max_cat) * 100 if max_cat > 0 else 0
        
        for mood, count in moods["mood_distribution"].items():
            radar_data[f"mood_{mood}"] = (count / max_mood) * 100 if max_mood > 0 else 0
        
        return {
            "worker_id": worker_id,
            "radar_data": radar_data
        }
    
    async def generate_suggestions(self, db: AsyncSession, worker_id: str) -> List[str]:
        """Generate suggestions based on analytics"""
        try:
            engagement = await self.analyze_engagement_patterns(db, worker_id)
            categories = await self.analyze_content_categories(db, worker_id)
            moods = await self.analyze_mood_patterns(db, worker_id)
            
            suggestions = []
            
            # Based on engagement
            if engagement["success_rate"] < 0.7:
                suggestions.append("Consider reviewing your interaction strategy - success rate is below 70%")
            
            # Based on peak hours
            if engagement["peak_hours"]:
                peak_hour = engagement["peak_hours"][0]["hour"]
                suggestions.append(f"Your most active time is around {peak_hour}:00 - consider scheduling important activities then")
            
            # Based on content
            if categories["top_categories"]:
                top_cat = categories["top_categories"][0][0]
                suggestions.append(f"You engage most with {top_cat} content - explore related topics")
            
            # Based on mood
            dominant_mood = moods["dominant_mood"]
            suggestions.append(f"Your dominant mood is {dominant_mood} - consider if this aligns with your goals")
            
            return suggestions if suggestions else ["Continue monitoring your patterns for more insights"]
        
        except Exception as e:
            logger.error(f"Suggestion generation error: {e}")
            return ["Unable to generate suggestions at this time"]
    
    def _get_most_common(self, activities: List[Activity], field: str) -> List[Dict]:
        """Get most common values from activities"""
        counts = {}
        for activity in activities:
            value = getattr(activity, field, None)
            if value:
                counts[value] = counts.get(value, 0) + 1
        
        return sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _calculate_success_rate(self, activities: List[Activity]) -> float:
        """Calculate success rate from activities"""
        if not activities:
            return 0.0
        
        successful = sum(1 for a in activities if a.result == "success")
        return successful / len(activities)
    
    def _extract_categories(self, text: str) -> List[str]:
        """Extract content categories from text"""
        found = []
        text_lower = text.lower()
        
        for category in self.content_categories:
            if category in text_lower:
                found.append(category)
        
        return found if found else ["general"]
    
    def _extract_moods(self, text: str) -> List[str]:
        """Extract moods from text"""
        found = []
        text_lower = text.lower()
        
        for mood in self.moods:
            if mood in text_lower:
                found.append(mood)
        
        return found if found else ["neutral"]


# Global analytics agent instance
analytics_agent = AnalyticsAgent()
