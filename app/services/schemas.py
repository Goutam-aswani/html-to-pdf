from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum

class PDFFormat(str, Enum):
	A4 = "A4"
	A3 = "A3"
	LETTER = "Letter"
	LEGAL = "Legal"

class PDFOrientation(str, Enum):
	PORTRAIT = "portrait"
	LANDSCAPE = "landscape"

class AdvancedPDFRequest(BaseModel):
	html_content: str = Field(..., description="HTML content to convert")
	# PDF Options
	format: PDFFormat = Field(default=PDFFormat.A4, description="Page format")
	orientation: PDFOrientation = Field(default=PDFOrientation.PORTRAIT)
	print_background: bool = Field(default=True, description="Include background graphics")
	margin: Optional[Dict[str, str]] = Field(
		default={"top": "1in", "bottom": "1in", "left": "1in", "right": "1in"}
	)
	# Advanced Options
	scale: float = Field(default=1.0, ge=0.1, le=2.0, description="Scale factor")
	page_ranges: Optional[str] = Field(default=None, description="Page ranges to print")
	header_template: Optional[str] = Field(default=None)
	footer_template: Optional[str] = Field(default=None)
	display_header_footer: bool = Field(default=False)
	# Wait Options
	wait_for_selector: Optional[str] = Field(default=None)
	wait_for_timeout: Optional[int] = Field(default=None, ge=0, le=30000)
	wait_for_network_idle: bool = Field(default=False)
	# LangChain Integration
	use_langchain_processing: bool = Field(default=False)
	document_template: Optional[str] = Field(default=None)

class BatchPDFRequest(BaseModel):
	requests: List[AdvancedPDFRequest] = Field(..., max_items=10)
	merge_pdfs: bool = Field(default=False, description="Merge all PDFs into one")
