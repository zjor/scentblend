# ScentBlend — Domain Model

Draft interpretation of ontology-session.png. Context boundaries and cardinalities below are proposals for validation, not confirmed business rules.

Board: https://www.tldraw.com/f/te8epn6uI0butObzmZ6fO

## Context map

```mermaid
flowchart TD
CRM["CRM<br/>Organizations · Contacts · Opportunities"]
CAT["Catalog<br/>Products · Services · Categories"]
COM["Agreements & orders<br/>Contracts · Orders · Recurring agreements"]
INV["Procurement & inventory<br/>Materials · Purchasing · Stock"]
DEL["Service delivery<br/>Sites · Installations · Visits · Events"]
BILL["Billing & payments<br/>Invoices · Payment allocations"]
EXT["External systems<br/>Fakturoid · Bank"]
CRM -->|"customer / won opportunity"| COM
CAT -->|"offering and specification"| COM
COM -->|"fulfilment requirements"| DEL
COM -->|"billing terms"| BILL
INV -->|"materials and devices"| DEL
DEL -->|"completed work / consumption"| BILL
BILL <-->|"invoice and transaction synchronization"| EXT
classDef crm fill:#dbeafe,stroke:#2563eb
classDef commercial fill:#ede9fe,stroke:#7c3aed
classDef inventory fill:#dcfce7,stroke:#16a34a
classDef delivery fill:#fef3c7,stroke:#d97706
classDef finance fill:#fee2e2,stroke:#dc2626
class CRM,CAT crm
class COM commercial
class INV inventory
class DEL delivery
class BILL,EXT finance
```

## Entity model

An asterisk (*) marks a proposed entity or reinterpretation. Other entity labels come from the sketch; relationships below reflect the proposed model. Deal is interpreted as Opportunity, distinct from Order. Customer and Supplier become roles rather than exclusive organization subclasses.

```mermaid
flowchart TD
subgraph CRM["1 · CRM"]
ORG["Organization"]
CONTACT["Contact"]
ROLE["Customer / Supplier roles *"]
OPP["Opportunity *<br/>Clarifies Deal"]
ORG -->|"has 0..n affiliations"| CONTACT
ORG -->|"has 0..n"| ROLE
ORG -->|"has 0..n"| OPP
end
subgraph COMM["2 · Agreements & orders"]
CONTRACT["Contract<br/>Start date · Period · Terms"]
ORDER["Order<br/>Clarifies Deal / Order"]
LINE["Order line *<br/>Quantity · Agreed price"]
REC["Recurring agreement *<br/>Service cadence ≠ billing cadence"]
CONTRACT -->|"governs 0..n"| ORDER
ORDER -->|"contains 1..n"| LINE
CONTRACT -->|"may define 0..n"| REC
REC -->|"generates"| ORDER
end
subgraph CAT["3 · Catalog"]
OFFER["Offering *"]
PRODUCT["Product"]
SERVICE["Service"]
TAX["Classification<br/>White/private label · Merch<br/>B2C channel · Event types"]
OFFER -->|"kind"| PRODUCT
OFFER -->|"kind"| SERVICE
OFFER -->|"classified by"| TAX
end
subgraph STOCK["4 · Procurement & inventory"]
MAT["Material"]
BOM["Recipe / Bill of materials *"]
MOVE["Stock movement *"]
PO["Purchase order *"]
BOM -->|"requires quantities of"| MAT
MOVE -->|"changes balance of"| MAT
PO -->|"receives through"| MOVE
end
subgraph DELIVERY["5 · Service delivery — proposed"]
SITE["Customer site *"]
INSTALL["Installation *"]
DEVICE["Device *"]
JOB["Service / event job *<br/>Scenting · Decoration · Workshop · Refill"]
SITE -->|"hosts 0..n"| INSTALL
INSTALL -->|"uses"| DEVICE
SITE -->|"has 0..n"| JOB
end
subgraph FIN["6 · Billing & payments"]
INVOICE["Invoice"]
ALLOC["Payment allocation *<br/>Matched amount"]
TX["Bank transaction"]
INVOICE -->|"has 0..n"| ALLOC
TX -->|"has 0..n"| ALLOC
end
ORG -->|"client signs 0..n"| CONTRACT
OPP -->|"when won, may produce"| ORDER
LINE -->|"references one"| OFFER
PRODUCT -->|"specified by"| BOM
ROLE -->|"supplier fulfils"| PO
ORG -->|"customer operates 0..n"| SITE
ORDER -->|"requires 0..n"| JOB
JOB -->|"consumes via"| MOVE
ORDER -->|"billed through; policy TBD"| INVOICE
classDef proposed fill:#fef3c7,stroke:#d97706,stroke-dasharray:5 5
class ROLE,OPP,LINE,REC,OFFER,BOM,MOVE,PO,SITE,INSTALL,DEVICE,JOB,ALLOC proposed
```

## Scope

- Company: organizations, contacts, catalog, materials.
- Customer / agreement: opportunities, contracts, pricing, recurrence.
- Site: installations, devices, service schedules.
- Execution: orders, jobs, stock movements, invoices, transactions.

Scope describes applicability; bounded contexts own meaning and business rules. Context boundaries do not require separate deployed services.

## Open decisions

- Can orders exist without a contract, especially B2C?
- Can one invoice consolidate several orders? Are partial invoices needed?
- Can a contact represent multiple organizations?
- What does the dashed Material connection in the sketch mean?
- Which entity owns the handwritten status/type enums?
- Are refills sold as goods, a service, or both?
- Separate service cadence, invoicing cadence, and contract duration.
- Validate stock locations, batches, material recipes, and device ownership.

Fakturoid and Bank are external systems. Invoice records and transaction records need explicit synchronization ownership. Payment allocation supports partial payments and transfers covering multiple invoices.

