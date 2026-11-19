import os
import sys

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv

load_dotenv()
ocr_client = DocumentIntelligenceClient(
    endpoint=os.environ["DOCINT_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["DOCINT_KEY"]),
)


def extract_text(data: bytes) -> str:
    """Read the text in a PDF or an image, including scans and screenshots."""
    poller = ocr_client.begin_analyze_document("prebuilt-read", AnalyzeDocumentRequest(bytes_source=data))
    return poller.result().content


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        print(extract_text(f.read()))