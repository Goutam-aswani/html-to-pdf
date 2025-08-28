from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import StreamingResponse
from app.services.pdf_service import EnhancedPDFService
from app.services.schemas import AdvancedPDFRequest
import io
from app.utils.performance_monitor import PerformanceMonitor
import os
from dotenv import load_dotenv

app = FastAPI(title="HTML to PDF Converter")
pdf_service = EnhancedPDFService()
performance_monitor = PerformanceMonitor()
load_dotenv()
@app.on_event("startup")
async def startup_event():
	await pdf_service.initialize()

@app.on_event("shutdown")
async def shutdown_event():
	await pdf_service.cleanup()

BROWSER_POOL_SIZE = int(os.getenv("BROWSER_POOL_SIZE", 3))
MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", 10))

@app.post("/convert-html-to-pdf")
async def convert_html_to_pdf(request: AdvancedPDFRequest):
	try:
		# Prepare PDF options from request
		pdf_options = {
			"format": request.format.value,
			"landscape": request.orientation == "landscape",
			"print_background": request.print_background,
			"margin": request.margin,
			"scale": request.scale,
			"page_ranges": request.page_ranges,
			"header_template": request.header_template,
			"footer_template": request.footer_template,
			"display_header_footer": request.display_header_footer,
		}
		# Remove None values
		pdf_options = {k: v for k, v in pdf_options.items() if v is not None}
		wait_options = {
			"wait_for_selector": request.wait_for_selector,
			"wait_for_timeout": request.wait_for_timeout,
		}
		wait_options = {k: v for k, v in wait_options.items() if v is not None}
		pdf_bytes = await pdf_service.convert_html_to_pdf(
			request.html_content,
			pdf_options=pdf_options,
			wait_options=wait_options
		)
		return StreamingResponse(
			io.BytesIO(pdf_bytes),
			media_type="application/pdf",
			headers={"Content-Disposition": "attachment; filename=document.pdf"}
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
	"""Health check endpoint for load balancers"""
	try:
		resources = await performance_monitor.check_system_resources()
		# Test basic PDF generation
		test_html = "<html><body>Health Check</body></html>"
		test_pdf = await pdf_service.convert_html_to_pdf(test_html)
		return {
			"status": "healthy",
			"resources": resources,
			"pdf_generation": "working",
			"browser_pool_size": pdf_service.browser_pool.available_browsers.qsize()
		}
	except Exception as e:
		return {"status": "unhealthy", "error": str(e)}

@app.get("/metrics")
async def get_metrics():
	"""Metrics endpoint for monitoring"""
	resources = await performance_monitor.check_system_resources()
	return {
		"memory_usage": resources['memory_percent'],
		"cpu_usage": resources['cpu_percent'],
		"available_browsers": pdf_service.browser_pool.available_browsers.qsize(),
		"total_browsers": len(pdf_service.browser_pool.browsers)
	}
