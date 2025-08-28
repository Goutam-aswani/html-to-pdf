import psutil
import asyncio
from typing import Dict
import logging

class PerformanceMonitor:
    def __init__(self, memory_threshold: float = 80.0):
        self.memory_threshold = memory_threshold
        self.logger = logging.getLogger(__name__)
    
    async def check_system_resources(self) -> Dict[str, float]:
        """Monitor system resources"""
        memory_percent = psutil.virtual_memory().percent
        cpu_percent = psutil.cpu_percent(interval=1)
        if memory_percent > self.memory_threshold:
            self.logger.warning(f"High memory usage: {memory_percent}%")
        return {
            'memory_percent': memory_percent,
            'cpu_percent': cpu_percent,
            'available_memory': psutil.virtual_memory().available
        }
    
    async def restart_browser_if_needed(self, browser_pool):
        """Restart browsers if resource usage is too high"""
        resources = await self.check_system_resources()
        if resources['memory_percent'] > 90:
            self.logger.info("Restarting browser pool due to high memory usage")
            await browser_pool.cleanup()
            await browser_pool.initialize()
