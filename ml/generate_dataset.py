from pathlib import Path
import random
import pandas as pd

rng = random.Random(42)

companies = [
    "Nova Technologies", "Maple Consulting",
    "Atlas Solutions", "Horizon Systems",
    "Vertex Digital", "Pacific Services",
    "Summit Group", "Oakwood Industries",
    "Cedar Engineering", "Northstar Retail",
    "Bluewater Logistics", "Silverline Motors",
    "Greenfield Research", "Riverstone Design",
    "Metro Supplies", "Pioneer Software",
]

people = [
    "Alex Morgan", "Jordan Taylor", "Sam Wilson",
    "Casey Martin", "Jamie Brown", "Robin Lee",
    "Chris Walker", "Morgan Clark",
]

services = [
    "software development", "technical support",
    "business consulting", "data analysis",
    "vehicle repairs", "office supplies",
    "equipment rental", "cloud hosting",
    "professional training", "website maintenance",
    "electrical installation", "delivery services",
]

templates = {
    "invoice": [
        "Invoice {number}. Bill to {company}. {service}. Total due ${amount}.",
        "Tax invoice. Customer {company}. Subtotal ${amount}. Payment pending.",
        "Please remit ${amount} for {service} by {date}.",
        "Billing statement. Outstanding balance ${amount}. Account {number}.",
        "Commercial invoice. Seller {company}. Buyer {person}. Amount payable ${amount}.",
        "Invoice date {date}. Payment terms net 30. Balance due ${amount}.",
        "Item description: {service}. Quantity 1. Unit price ${amount}. Amount due.",
        "Accounts receivable notice. Invoice {number} remains unpaid.",
        "Pro forma invoice for {service}. Estimated total ${amount}.",
        "Professional fees billed to {company}. Payment requested.",
        "Invoice #{number}. Purchase order reference. Due date {date}.",
        "Monthly subscription billing. {service}. Amount outstanding ${amount}.",
        "Sales invoice. Ship to {person}. Bill to {company}. Payment due.",
        "Consulting charges for {service}. Total payable ${amount}.",
        "Supplier invoice. Remittance instructions enclosed. Reference {number}.",
        "Final invoice for completed work. Remaining balance ${amount}.",
        "Payment request. Customer account {number}. Unpaid charges.",
        "Invoice summary. Previous balance and current charges. Total ${amount}.",
        "Freight invoice. Transportation services supplied to {company}.",
        "Utility bill. Billing period ending {date}. Please pay ${amount}.",
        "Service charges. Invoice issued by {company}. Settlement required.",
        "Invoice details. Description {service}. Sales tax included. Balance due.",
        "Deposit invoice. Advance payment of ${amount} requested.",
        "Invoice for materials and labour. Payment deadline {date}.",
        "Electronic invoice. Reference {number}. Status awaiting payment.",
        "Amount owed to {company}: ${amount}. Payment instructions follow.",
        "Customer billing document. Charges for {service}. Unsettled balance.",
        "Statement of charges. Invoice number {number}. Credit terms apply.",
        "Accounts payable document. Vendor {company}. Total due ${amount}.",
        "Invoice issued to {person}. Services rendered. Payment not yet received.",
    ],

    "receipt": [
        "Receipt {number}. Payment received from {company}. Amount paid ${amount}.",
        "Transaction confirmation. Card payment approved for ${amount}.",
        "Sales receipt. Customer {person}. Total paid ${amount}.",
        "Cash receipt. Received ${amount} on {date}.",
        "Purchase confirmation. {service}. Payment completed.",
        "Receipt number {number}. Subtotal and sales tax. Paid in full.",
        "Payment acknowledgment. Thank you for your payment.",
        "Retail receipt. Quantity 1. Unit price ${amount}. Cash tendered.",
        "Point of sale transaction. Authorization code {number}. Approved.",
        "Electronic receipt. Customer {person}. Payment method debit card.",
        "Order confirmation. Amount charged ${amount}. Transaction successful.",
        "Official receipt issued by {company}. Payment collected.",
        "Receipt for services. Bill to {person}. Balance remaining zero.",
        "Payment receipt. Invoice reference {number}. Amount settled ${amount}.",
        "Purchase receipt. Item description {service}. Total including tax.",
        "Restaurant receipt. Total ${amount}. Card payment accepted.",
        "Bank transfer confirmation. Funds received by {company}.",
        "Receipt date {date}. Merchant {company}. Transaction complete.",
        "Proof of payment. Customer {person}. No outstanding balance.",
        "Paid receipt. Billing address recorded. Payment received in full.",
        "Refund receipt. Amount returned ${amount}. Transaction processed.",
        "Store purchase record. Cash received and change returned.",
        "Receipt for invoice {number}. Payment status settled.",
        "Cardholder receipt. Merchant copy. Authorization successful.",
        "Payment voucher. Received from {company} on {date}.",
        "Online purchase receipt. Order paid. Thank you for shopping.",
        "Receipt summary. Unit price and amount. Total payment collected.",
        "Service receipt. Labour and materials. Paid by customer.",
        "Donation receipt. Contribution received from {person}.",
        "Receipt of funds. Transaction reference {number}. Payment confirmed.",
    ],

    "contract": [
        "Service agreement between {company} and {person}. Terms and conditions apply.",
        "Employment contract. Duties and responsibilities of both parties.",
        "This agreement establishes obligations regarding {service}.",
        "The parties agree to the following contractual provisions.",
        "Lease agreement. Tenant and landlord accept the rental conditions.",
        "Confidentiality agreement. Disclosure of protected information is prohibited.",
        "Contract reference {number}. Effective date {date}.",
        "Supplier agreement. Delivery obligations and payment terms.",
        "Independent contractor agreement for {service}.",
        "The parties shall comply with applicable laws and regulations.",
        "Termination of this agreement requires written notice.",
        "Licensing agreement. Intellectual property rights remain with {company}.",
        "Partnership agreement. Responsibilities and profit sharing.",
        "Purchase agreement. Buyer and seller accept the stated conditions.",
        "Non-disclosure agreement between {person} and {company}.",
        "Maintenance contract. Service obligations and warranty provisions.",
        "Agreement executed by authorized representatives of both parties.",
        "Consulting agreement. Compensation shall be ${amount}.",
        "Contract amendment. All remaining clauses continue in effect.",
        "This document constitutes a legally binding agreement.",
        "Subcontractor agreement. Scope of work includes {service}.",
        "Rental contract. Security deposit and duration specified.",
        "The contractor shall deliver the agreed services.",
        "Distribution agreement. Territory and exclusivity provisions.",
        "Contractual terms include liability and dispute resolution.",
        "Agreement renewal. Effective from {date}.",
        "Settlement agreement. Parties accept mutual obligations.",
        "Master services agreement. Statements of work are incorporated.",
        "Contract for sale. Ownership transfers according to agreed terms.",
        "Agreement signed by {person} on behalf of {company}.",
    ],

    "report": [
        "Quarterly performance report. Revenue reached ${amount}.",
        "Executive summary. Findings indicate improved operational efficiency.",
        "Research report. Methodology, observations and conclusions.",
        "Annual financial report for {company}. Revenue and expenses reviewed.",
        "Project status report. Progress, risks and upcoming milestones.",
        "Technical assessment. Results and recommendations for {service}.",
        "Incident report. Investigation findings and corrective actions.",
        "Market analysis. Trends and competitive positioning.",
        "Monthly operations report. Key performance indicators.",
        "Evaluation report. Objectives, measurements and outcomes.",
        "Audit report. Compliance findings and recommendations.",
        "Sales performance analysis. Regional results and growth.",
        "Environmental assessment. Observations and measured impacts.",
        "Research findings. Data collection and statistical analysis.",
        "Progress report for {company}. Completed activities and next steps.",
        "Quality assurance report. Defects and testing outcomes.",
        "Financial analysis. Budget variance and expenditure trends.",
        "System performance report. Availability and response times.",
        "Customer satisfaction survey. Results and interpretation.",
        "Feasibility study. Alternatives, constraints and recommendations.",
        "Management report. Strategic objectives and operational results.",
        "Security assessment. Identified risks and mitigation measures.",
        "Experiment report. Hypothesis, procedure and results.",
        "Weekly activity report. Accomplishments and outstanding issues.",
        "Inspection report. Observed conditions and required improvements.",
        "Data analysis report. Patterns, limitations and conclusions.",
        "Project completion report. Deliverables and lessons learned.",
        "Business intelligence report. Metrics and comparative analysis.",
        "Performance review. Achievements and areas for improvement.",
        "Assessment summary prepared by {person}. Findings dated {date}.",
    ],

    "letter": [
        "Dear {person}, I am writing regarding your recent request. Kind regards.",
        "To whom it may concern, please accept this formal correspondence.",
        "Dear Sir or Madam, thank you for your consideration. Yours faithfully.",
        "Dear Hiring Manager, I wish to apply for the advertised position.",
        "Dear Admissions Committee, I would like to express my interest.",
        "Dear {person}, please accept my sincere apologies. Best regards.",
        "Dear Customer, we appreciate your continued support. Sincerely.",
        "Dear Professor, I am contacting you regarding my application.",
        "Dear Manager, I would like to request a meeting at your convenience.",
        "Dear Colleague, thank you for your assistance with the project.",
        "I am pleased to recommend {person} for this opportunity.",
        "Dear {company}, I am writing to inquire about available services.",
        "Please accept this letter as formal notice of my resignation.",
        "Dear Selection Committee, I wish to submit my candidacy.",
        "Dear Friend, I hope this message finds you well.",
        "Dear Representative, I would appreciate further information.",
        "Dear Director, I am requesting your approval. Respectfully yours.",
        "Letter of recommendation for {person}. I strongly support the application.",
        "Dear Applicant, we are pleased to inform you of our decision.",
        "Dear Team, I would like to express my gratitude. Warm regards.",
        "Dear Coordinator, please consider my request for assistance.",
        "I am writing to follow up on our previous correspondence.",
        "Dear {person}, congratulations on your recent achievement.",
        "Dear Employer, please find my application enclosed. Yours sincerely.",
        "Dear Officer, I wish to clarify the circumstances of my request.",
        "Dear Committee Members, thank you for reviewing my submission.",
        "Dear Client, we regret any inconvenience caused. Kind regards.",
        "Dear Administrator, I am requesting confirmation of my registration.",
        "Dear Supervisor, I would appreciate the opportunity to discuss this matter.",
        "Personal correspondence dated {date}. With best wishes, {person}.",
    ],
}

records = []

for label, examples in templates.items():
    for i in range(2000):
        template_id = i % len(examples)

        text = examples[template_id].format(
            company=rng.choice(companies),
            person=rng.choice(people),
            service=rng.choice(services),
            number=rng.randint(1000, 999999),
            amount=f"{rng.uniform(20, 50000):,.2f}",
            date=f"2026-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",
        )

        # Neutral metadata shared across all categories.
        metadata = rng.choice([
            "Reference", "Document ID",
            "Record number", "File reference"
        ])

        text += f" {metadata}: {rng.randint(100000, 999999)}."

        # Formatting variations.
        if rng.random() < 0.25:
            text = text.upper()
        elif rng.random() < 0.25:
            text = text.lower()

        if rng.random() < 0.20:
            text = text.replace(". ", "\n")

        # Simulate occasional OCR character errors.
        if rng.random() < 0.15:
            position = rng.randrange(len(text))
            replacements = {
                "o": "0", "O": "0",
                "l": "1", "I": "1",
                "e": "c", "s": "5",
            }

            char = text[position]
            text = (
                text[:position]
                + replacements.get(char, char)
                + text[position + 1:]
            )

        records.append({
            "text": text,
            "label": label,
            "template_id": f"{label}_{template_id}",
        })

df = pd.DataFrame(records).sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

Path("data/raw").mkdir(parents=True, exist_ok=True)

df.to_csv("data/raw/documents.csv", index=False)

print("Dataset generated successfully")
print("Documents:", len(df))
print("Unique templates:", df["template_id"].nunique())
print(df["label"].value_counts())
