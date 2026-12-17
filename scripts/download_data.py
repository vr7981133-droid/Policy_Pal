import requests
from pathlib import Path


OUTPUT_FOLDER = Path("data/pdfs")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


DOCUMENTS = {
    "CP_Act_2019.pdf":
    "https://consumeraffairs.gov.in/public/upload/files/CP%20Act%202019_1732700731.pdf",

    "Ecommerce_Rules_2020.pdf":
    "https://consumeraffairs.gov.in/public/upload/files/E%20commerce%20rules_1732703966.pdf",

    "Mediation_Rules_2020.pdf":
    "https://consumeraffairs.gov.in/public/upload/files/Mediation%20Rules_1732703912.pdf",

    "Ecommerce_Corrigendum_2020.pdf":
    "https://consumeraffairs.gov.in/public/upload/files/Corrigendum%20to%20e%20commerce%20rules_1732704181.pdf",

    "Direct_Selling_Rules_2021.pdf":
    "https://consumeraffairs.gov.in/public/upload/files/232214_1732704293.pdf"
}


for filename, url in DOCUMENTS.items():

    destination = OUTPUT_FOLDER / filename

    if destination.exists() and destination.stat().st_size > 1000:
        print("Already downloaded:", filename)
        continue

    try:

        print("\nDownloading:", filename)

        response = requests.get(
            url,
            timeout=60,
            headers={"User-Agent": "PolicyPal/1.0"}
        )

        response.raise_for_status()

        if not response.content.startswith(b"%PDF"):
            raise ValueError("The downloaded file is not a PDF.")

        destination.write_bytes(response.content)

        print("Successfully downloaded:", filename)

    except Exception as error:

        print("Download failed:", filename)
        print("Reason:", error)


print("\nPDF download process completed.")