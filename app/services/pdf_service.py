from app.utils.browser_manager import BrowserPool
from contextlib import asynccontextmanager
from typing import Optional

class EnhancedPDFService:
    def __init__(self, pool_size: int = 3):
        self.browser_pool = BrowserPool(pool_size)
        self.initialized = False
    
    async def initialize(self):
        if not self.initialized:
            await self.browser_pool.initialize()
            self.initialized = True
    
    @asynccontextmanager
    async def get_browser_context(self):
        """Context manager for browser usage"""
        browser = await self.browser_pool.acquire_browser()
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        try:
            yield context
        finally:
            await context.close()
            await self.browser_pool.release_browser(browser)
    
    async def convert_html_to_pdf(
        self,
        html_content: str,
        pdf_options: Optional[dict] = None,
        wait_options: Optional[dict] = None
    ) -> bytes:
        """Enhanced HTML to PDF conversion with optimizations"""
        async with self.get_browser_context() as context:
            page = await context.new_page()
            await page.set_content(html_content)
            # Wait based on options
            if wait_options:
                if wait_options.get('wait_for_selector'):
                    await page.wait_for_selector(wait_options['wait_for_selector'])
                elif wait_options.get('wait_for_timeout'):
                    await page.wait_for_timeout(wait_options['wait_for_timeout'])
            pdf_options = pdf_options or {}
            pdf_options.setdefault('format', 'A4')
            pdf_options.setdefault('print_background', True)
            pdf_bytes = await page.pdf(**pdf_options)
            return pdf_bytes
    
    async def cleanup(self):
        await self.browser_pool.cleanup()
