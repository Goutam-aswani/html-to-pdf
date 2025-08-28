
import asyncio
from playwright.async_api import async_playwright, Browser
from typing import List, Optional
import logging

class BrowserPool:
	def __init__(self, pool_size: int = 3):
		self.pool_size = pool_size
		self.browsers: List[Browser] = []
		self.available_browsers = asyncio.Queue()
		self.playwright = None
		self.logger = logging.getLogger(__name__)
    
	async def initialize(self):
		"""Initialize browser pool"""
		self.playwright = await async_playwright().start()
		for _ in range(self.pool_size):
			browser = await self.playwright.chromium.launch(
				headless=True,
				args=self._get_optimized_args()
			)
			self.browsers.append(browser)
			await self.available_browsers.put(browser)
    
	def _get_optimized_args(self) -> List[str]:
		"""Get optimized Chrome arguments for reduced resource usage"""
		return [
			'--headless=new',
			'--no-sandbox',
			'--disable-dev-shm-usage',
			'--disable-gpu',
			'--disable-extensions',
			'--disable-plugins',
			'--disable-images',
			'--disable-web-security',
			'--disable-features=TranslateUI',
			'--memory-pressure-off',
			'--window-size=1920,1080',
			'--single-process',
			'--disable-background-timer-throttling'
		]
    
	async def acquire_browser(self) -> Browser:
		"""Acquire browser from pool"""
		return await self.available_browsers.get()
    
	async def release_browser(self, browser: Browser):
		"""Return browser to pool"""
		await self.available_browsers.put(browser)
    
	async def cleanup(self):
		"""Cleanup all browsers"""
		for browser in self.browsers:
			await browser.close()
		if self.playwright:
			await self.playwright.stop()
