from langchain.document_loaders import HTMLLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from typing import List
from app.services.pdf_service import EnhancedPDFService

class LangChainPDFService:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    async def process_documents_to_pdf(
        self, 
        documents: List[Document],
        template_path: str = None # type: ignore 
    ) -> bytes:
        """Process LangChain documents into structured PDF"""
        # Process and split documents
        split_docs = self.text_splitter.split_documents(documents)
        # Generate HTML from processed documents
        html_content = self._generate_html_from_documents(
            split_docs, 
            template_path
        )
        # Convert to PDF using existing service
        pdf_service = EnhancedPDFService()
        await pdf_service.initialize()
        return await pdf_service.convert_html_to_pdf(html_content)
    
    def _generate_html_from_documents(
        self, 
        documents: List[Document],
        template_path: str = None  # type: ignore
    ) -> str:
        """Generate HTML from processed documents"""
        from jinja2 import Template, FileSystemLoader, Environment
        if template_path:
            env = Environment(loader=FileSystemLoader('.'))
            template = env.get_template(template_path)
        else:
            template = Template(self._get_default_template())
        return template.render(documents=documents)
    
    def _get_default_template(self) -> str:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset=\"utf-8\">
            <title>Processed Document</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .document { margin-bottom: 30px; page-break-inside: avoid; }
                .metadata { color: #666; font-size: 0.9em; margin-bottom: 10px; }
            </style>
        </head>
        <body>
            {% for doc in documents %}
            <div class=\"document\">
                <div class=\"metadata\">
                    Source: {{ doc.metadata.get('source', 'Unknown') }}
                </div>
                <div class=\"content\">{{ doc.page_content }}</div>
            </div>
            {% endfor %}
        </body>
        </html>
        """
