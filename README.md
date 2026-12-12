# openbb-recoupiq

UK statutory company facts, insolvency notices, secured charges, director bans, and parent LEI lookups for OpenBB and Python AI agents, powered by [RecoupIQ](https://recoup-iq.tech).

All records are dated public facts from UK official registers (Companies House and The Gazette). Results are facts to verify, not investment or legal advice. On listed UK share issuers, RecoupIQ returns dated statutory facts only, with no score or band.

## Install

```bash
pip install git+https://github.com/recoupiq/openbb-recoupiq.git
```

## Quick Start (No API Key Required for Status)

```python
from openbb_recoupiq import company_status, company_status_batch

tesco = company_status("00445790")
print(tesco["companyName"], tesco["status"], tesco["recordDate"])

batch = company_status_batch(["00445790", "03782379"])
```

## Paid Per-Part Lookups (Charges, Insolvency, Parent LEI, Filings)

Prepaid USD agent credit is available from `USD 5` via Stripe Machine Payments at `https://recoup-iq.tech/api/v1/agent/credit?topup=T5`, and all active parts are listed in JSON at `https://recoup-iq.tech/agents.json`.

```python
from openbb_recoupiq import company_part

# Examples: P5 secured charges, P3 Gazette insolvency, P11 director bans, A39 parent LEI, C4 public contracts
charges = company_part("P5", "00445790", api_key="riq_live_YOUR_KEY")
```

## Support and Terms

- Portal: https://recoup-iq.tech/developers
- Agent catalogue: https://recoup-iq.tech/agents.json
- Terms: https://recoup-iq.tech/terms
- Contact: contact@recoup-iq.tech
