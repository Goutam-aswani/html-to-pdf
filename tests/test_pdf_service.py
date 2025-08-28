import pytest
import asyncio
from app.services.pdf_service import EnhancedPDFService

@pytest.fixture
async def pdf_service():
    service = EnhancedPDFService(pool_size=2)
    await service.initialize()
    yield service
    await service.cleanup()

@pytest.mark.asyncio
async def test_basic_html_conversion(pdf_service):
    html = "<html><body><h1>Test PDF</h1></body></html>"
    pdf_bytes = await pdf_service.convert_html_to_pdf(html)
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b'%PDF')

@pytest.mark.asyncio
async def test_concurrent_conversions(pdf_service):
    html = "<html><body><h1>Concurrent Test {}</h1></body></html>"
    tasks = [
        pdf_service.convert_html_to_pdf(html.format(i))
        for i in range(5)
    ]
    results = await asyncio.gather(*tasks)
    assert all(len(pdf) > 0 for pdf in results)

@pytest.mark.asyncio
async def test_browser_pool_resource_management(pdf_service):
    # Test that browsers are properly reused
    initial_pool_size = pdf_service.browser_pool.available_browsers.qsize()
    html = "<html><body><h1>Pool Test</h1></body></html>"
    await pdf_service.convert_html_to_pdf(html)
    final_pool_size = pdf_service.browser_pool.available_browsers.qsize()
    assert initial_pool_size == final_pool_size
