from google.cloud import documentai
from google.cloud import storage

PROJECT_ID = "info520-capstone-jacob-stevens"
LOCATION = "us"
PROCESSOR_ID = "5b3e996b81ac4954"

BUCKET_NAME = "campus_files"

doc_client = documentai.DocumentProcessorServiceClient()

processor_name = doc_client.processor_path(
    PROJECT_ID,
    LOCATION,
    PROCESSOR_ID
)

storage_client = storage.Client()
bucket = storage_client.bucket(BUCKET_NAME)

for blob in bucket.list_blobs(prefix="Library/"):

    if not blob.name.lower().endswith(".pdf"):
        continue

    print(f"Processing {blob.name}")

    pdf_content = blob.download_as_bytes()

    request = documentai.ProcessRequest(
        name=processor_name,
        raw_document=documentai.RawDocument(
            content=pdf_content,
            mime_type="application/pdf",
        ),
    )

    result = doc_client.process_document(request=request)

    txt_name = blob.name[:-4] + ".txt"

    bucket.blob(txt_name).upload_from_string(
        result.document.text,
        content_type="text/plain",
    )

    print(f"Created {txt_name}")
