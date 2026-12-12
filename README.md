# WhatsApp Order Processor

## Live Demo

- [Live Application](https://whatsapp-order-parser.streamlit.app/)
- [GitHub Repository](https://github.com/dhruvinaik/whatsapp-order-parser)

No installation is required to access the live demo.
Please use sample or synthetic messages only.

## Overview

WhatsApp Order Processor is an AI-assisted web application
designed for wholesale distributors who receive customer
orders through WhatsApp.

The application converts unstructured messages into
structured order records, matches products against a
predefined catalog, converts quantities into standard
units and flags incomplete or ambiguous orders for
manual review.

The goal is to reduce manual data entry, save processing
time and minimize order entry errors.

## Features

- Batch processing of WhatsApp messages.
- Supports English, Hindi and Hinglish messages.
- Extracts shop names, products, quantities and units.
- Matches products against a predefined product catalog.
- Converts cartons, cases, peti and dozens into base units.
- Identifies ambiguous and unknown products.
- Flags cancellations, repeat orders and missing information.
- Preserves delivery instructions and urgency in notes.
- Exports validated orders and flagged messages as CSV files.
- Provides a simple dashboard for non-technical staff.

## Technology Stack

- Python 3.12
- Streamlit
- Google Gemini 3.5 Flash Lite
- Google GenAI SDK
- Python CSV module
- Python-dotenv
- Git and GitHub

## How It Works

1. The user pastes WhatsApp messages into the application.
2. Gemini extracts structured information from each message.
3. Python validates the extracted information against
   the product catalog.
4. Quantities are converted into standard base units.
5. Valid orders are displayed in a structured table.
6. Ambiguous or incomplete orders are flagged with reasons.
7. The user can download the results as CSV files.

## Technical Approach

The application uses a hybrid approach combining
Generative AI and rule-based validation.

Gemini is responsible for understanding natural language
and extracting order information. Product matching,
quantity calculations and validation are handled using
Python rather than relying entirely on the AI model.

This approach reduces the risk of incorrect calculations,
hallucinated products and unsupported unit conversions.

## Project Structure

```text
whatsapp-order-parser/
├── data/
│   └── products.csv
├── src/
│   ├── ai_extractor.py
│   ├── order_processor.py
│   └── validator.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/dhruvinaik/whatsapp-order-parser.git
cd whatsapp-order-parser
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a .env file in the project root and add your
Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Run the application:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## User Guide

1. Paste one complete WhatsApp message per line.
2. Alternatively, click Load Sample Messages.
3. Click Process Orders.
4. Check the processing summary and valid order table.
5. Review flagged messages and their corresponding reasons.
6. Download the required CSV files.

## Sample Test Results

The application was tested using the nine sample messages
provided in the assignment.

| Metric | Result |
|---|---:|
| Messages processed | 9 |
| Valid order rows | 7 |
| Human review entries | 5 |

The initial testing identified a missing delivery instruction.
The extraction prompt was refined, and the affected message
was successfully retested.

These results represent initial functional testing and
should not be interpreted as production accuracy.

## Assumptions

- Each input line represents one complete WhatsApp message.
- The product catalog is the source of truth for product
  matching and quantity conversion.
- Missing units for packaged products are interpreted as
  base units, with the assumption recorded in the notes.
- Missing weight units for loose products require review.
- Orders without an identifiable shop name require review.
- Repeat orders and cancellations require manual handling
  because historical order records are unavailable.
- A maximum of 20 messages can be processed per batch.

## Security and Data Privacy

- API credentials are stored in environment variables.
- The .env file is excluded from version control.
- CSV values are sanitized to reduce formula injection risks.
- The application is intended for demonstration using
  synthetic or sample messages only.
- Messages are processed through an external Gemini API.
  Confidential customer information must not be entered.

## Limitations

- AI extraction may occasionally miss or misinterpret
  information.
- Product matching depends on predefined catalog aliases.
- API availability and free-tier limits may affect processing.
- Historical order lookup is not implemented.
- The application processes voice note transcripts,
  not actual audio recordings.
- Production accuracy requires further testing using
  a representative, labelled dataset.

## Future Improvements

- Integration with inventory and ERP systems.
- Historical order lookup for repeat orders.
- Customer and shop identification database.
- Improved multilingual product matching.
- Editable human review and approval workflow.
- Local AI processing for privacy-sensitive deployments.
- Automated accuracy monitoring and regression testing.

## AI Tools Used

ChatGPT was used as a development assistant for project,debugging, documentation and
implementation guidance.

Google Gemini was integrated into the application for
natural language order extraction.

The application was implemented and tested locally,
with outputs reviewed during development.

## Author

Dhruvi Naik
