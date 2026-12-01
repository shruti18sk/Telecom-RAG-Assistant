"""Build a 100-question labelled starter benchmark from the project's source files.

Review every question and relevant_doc_ids before treating the benchmark as final.
The labels are a human-authored starting point, not model-generated scores.
"""
from __future__ import annotations
import json
import os
import sqlite3
import pandas as pd

FAQ_PATH = "database/faq.csv"
TICKETS_PATH = "database/tickets.db"
OUTPUT_PATH = "evaluation/eval_dataset.json"

# Forty questions grounded in the eight-page Telecom Technical Reference Guide.
# Page numbers are human-readable and map to pdf-page-N in retrieval.py.
PDF_QA = [
 ("What are the main differences between 2G, 3G, 4G LTE and 5G?", "2G supports digital voice and basic SMS; 3G adds mobile broadband; 4G LTE is IP-based with VoLTE and higher speeds; 5G targets very high speed, low latency and dense device connectivity.", 1),
 ("Which mobile network frequency bands usually provide better indoor coverage?", "Lower-frequency bands such as 700 MHz and 800 MHz travel farther and penetrate buildings better than higher-frequency bands.", 1),
 ("Why does mmWave 5G have a shorter range than lower-frequency mobile bands?", "Higher frequencies such as mmWave carry more data but have shorter range and are blocked more easily by walls and obstacles.", 1),
 ("What is carrier aggregation in LTE-Advanced?", "LTE-Advanced combines multiple frequency bands through carrier aggregation to increase data speeds.", 1),
 ("What signal strength is considered poor in the guide?", "A signal below -100 dBm is considered poor; -85 to -100 dBm is marginal and above -85 dBm is good.", 2),
 ("What should a customer try first to clear a temporary mobile network glitch?", "Toggle airplane mode on for 10 seconds and then turn it off to force the device to re-register on the network.", 2),
 ("Where can a customer check or correct their mobile APN settings?", "Open Settings, then Mobile Network, then APN, and verify the APN name, username and password against the carrier's published settings.", 2),
 ("How should a customer safely reseat a physical SIM when connectivity is intermittent?", "Power off the device, remove the SIM, clean its gold contacts with a dry cloth and reseat it firmly.", 2),
 ("What should support do when a network outage is confirmed?", "Device-level troubleshooting will not restore service during a confirmed outage; the customer must wait for the network issue to be resolved.", 2),
 ("What information should be included when escalating a persistent connectivity issue?", "Raise a network investigation ticket with the customer's location coordinates, affected time windows and device model.", 2),
 ("What happens after a customer uses all high-speed data in a standard plan?", "The account is throttled to a reduced speed, typically 512 kbps on standard plans, for the rest of the billing cycle.", 3),
 ("What does the Fair Use Policy mean for an unlimited data plan?", "Unlimited plans may be subject to deprioritisation, typically above 100 GB per cycle, during congestion; it is temporary and applies on congested cells.", 3),
 ("How does data rollover work according to the guide?", "Unused high-speed data can carry into the next billing cycle up to one month's allowance, and rolled-over data is consumed before the current cycle's allowance.", 3),
 ("When do add-on data packs activate and how long are they valid?", "Add-on packs activate immediately after purchase and remain valid until the end of the current billing cycle; unused add-on data does not roll over.", 3),
 ("Does hotspot tethering use the same data allowance as normal phone usage?", "Hotspot usage draws from the same data allowance, although some plans have a separate hotspot sub-allowance.", 3),
 ("How does a phone authenticate when it connects to a roaming partner network?", "The visited network authenticates the customer through SS7 or Diameter signalling; the home network validates the subscription and authorises service.", 4),
 ("Which countries are listed in roaming Zone A?", "Zone A includes the EU, UK, Australia and New Zealand.", 4),
 ("How can a customer activate international roaming before travelling?", "Enable roaming in the MyTelecom app under Plan & Services > International Roaming, or call 611; network activation can take up to 15 minutes.", 4),
 ("Why might a customer briefly have no service after enabling roaming abroad?", "The home network's HLR record may need to be updated after roaming is enabled, causing a brief period without service.", 4),
 ("What are three common reasons for having no mobile service while abroad?", "Roaming may not be enabled on the account, network selection may not be set to Automatic, or the visited country may not be covered by roaming agreements.", 4),
 ("What information is stored on a SIM card?", "A SIM stores the IMSI, authentication keys and basic service configuration.", 5),
 ("What is the difference between an eSIM and a physical SIM?", "An eSIM is a chip soldered into the device and can be reprogrammed over the air using a QR or activation code, unlike a removable physical SIM.", 5),
 ("What is an iSIM?", "An iSIM integrates SIM functionality directly into the device's main System-on-Chip, reducing device size and power consumption.", 5),
 ("What happens after three incorrect SIM PIN attempts?", "The SIM becomes locked and requires a PUK code to unlock it.", 5),
 ("What identity checks are required before a SIM replacement?", "Agents must follow strict identity verification; in-store requests require government-issued photo ID and remote requests require multi-factor identity confirmation.", 5),
 ("What does VoLTE stand for and how does it carry calls?", "VoLTE means Voice over LTE; calls are transmitted as data packets over LTE using the IMS core.", 6),
 ("What three requirements are needed for VoLTE to work?", "The customer needs a compatible device, a VoLTE-enabled SIM and an account with VoLTE activated.", 6),
 ("Where can a customer enable VoLTE on most Android phones?", "On most Android devices, open Settings > Mobile Network > VoLTE and turn it on.", 6),
 ("What is Wi-Fi Calling useful for?", "VoWiFi extends IMS calling over Wi-Fi and is useful in places with poor indoor cellular coverage.", 6),
 ("What happens if a VoLTE call cannot be established?", "The network may fall back automatically to a 3G circuit-switched call, with lower audio quality and no simultaneous data capability.", 6),
 ("What is a Call Detail Record in telecom billing?", "A CDR is generated for each billable event such as a call, SMS or data session and is processed by the mediation layer before billing.", 7),
 ("When are autopay customers charged after invoice generation?", "Autopay customers are charged automatically 14 days after invoice generation.", 7),
 ("How are prepaid and postpaid accounts charged differently?", "Prepaid accounts are charged in real time and sessions can be rejected for insufficient balance; postpaid accounts accrue charges and are billed at cycle end.", 7),
 ("Why can a customer receive duplicate charges?", "Payment gateway retries during network timeouts can cause duplicate charges; the billing engine should detect them using idempotency keys, otherwise the extra charge is reversed manually.", 7),
 ("How are mid-cycle plan upgrades and downgrades billed?", "Mid-cycle upgrades are charged pro-rata from the change date, while downgrades take effect at the next billing cycle start.", 7),
 ("What can an attacker do by exploiting SS7 weaknesses?", "An attacker with SS7 access may intercept SMS, track device location and redirect calls; carriers use SS7 firewalls and anomaly detection to mitigate risk.", 8),
 ("What is international revenue share fraud?", "IRSF involves compromised PBX or customer accounts generating large volumes of calls to premium-rate international numbers for revenue share.", 8),
 ("How does a Wangiri one-ring scam work?", "A fraudster calls and hangs up after one ring; the victim may call back and reach a premium-rate number.", 8),
 ("What protections help prevent account takeover?", "Mitigations include mandatory two-factor authentication for account changes, anomaly detection for new devices or geographies, and step-up authentication for high-risk actions.", 8),
 ("What minimum information must an agent verify before disclosing account information?", "The agent must verify the account holder's full name, date of birth and either the account password or last four digits of the payment card on file.", 8),
 ("For how long should an account with a recent SIM swap receive elevated fraud monitoring?", "Accounts with recent SIM swaps should be flagged for elevated fraud monitoring for 30 days.", 8),
]

CROSS_QA = [
 ("A customer has no internet after switching from 3G to 4G. What checks and known fix should support consider?", "Check signal and APN settings, toggle airplane mode, and verify the APN. A resolved case restored service after resetting APN to the default value.", ["faq-3", "ticket-TK-001", "pdf-page-2"]),
 ("A customer reports slow data. What causes and checks are documented?", "Possible causes include congestion, weak signal or exhausting the high-speed data allowance; the guide recommends checking signal and network conditions.", ["faq-2", "pdf-page-2", "pdf-page-3"]),
 ("A customer has no signal at home and several nearby customers are affected. What should be investigated?", "Check local signal and outage status; a resolved case involved a faulty sector antenna affecting a suburban area.", ["faq-4", "faq-24", "ticket-TK-002", "ticket-TK-015", "pdf-page-2"]),
 ("A customer was charged for roaming before their bundle became active. How should this be explained?", "Usage before bundle activation can be charged at standard rates; the roaming guide says pre-bundle usage is not reversed.", ["faq-8", "faq-9", "ticket-TK-004", "pdf-page-4"]),
 ("A customer has no service in Japan even though roaming is enabled. What account setting may be missing?", "Roaming permissions may be limited to Europe; extend permissions to Asia-Pacific and check partner coverage and automatic network selection.", ["faq-9", "ticket-TK-012", "pdf-page-4"]),
 ("A customer cannot activate an eSIM because the QR code scan fails. What resolution has worked?", "A single-use QR code may have expired; generate a fresh eSIM provisioning code and send it to the customer.", ["faq-11", "ticket-TK-009", "pdf-page-5"]),
 ("A customer says their SIM is not recognised after a phone update. What remote action resolved a similar case?", "The SIM was soft-provisioned remotely through the BSS and the error cleared within 10 minutes.", ["faq-11", "ticket-TK-005", "pdf-page-5"]),
 ("A customer hears echo on calls and another customer has calls going to voicemail. What network/account causes are documented?", "Echo may be caused by a misconfigured echo cancellation setting; calls going directly to voicemail may be caused by call barring.", ["faq-6", "ticket-TK-007", "ticket-TK-017", "pdf-page-6"]),
 ("A customer cannot use VoLTE on a new handset despite having a compatible SIM and plan. What should be checked?", "Check device compatibility and the VoLTE whitelist; a parallel-import handset was not on the approved list and used 3G fallback.", ["faq-22", "ticket-TK-011", "pdf-page-6"]),
 ("A customer sees two identical monthly plan payments. What is the likely cause and remedy?", "A payment gateway retry during a network timeout caused a duplicate; confirm only one payment was received and refund the duplicate.", ["faq-16", "ticket-TK-006", "pdf-page-7"]),
 ("A customer cannot download an itemised bill. What workaround was used for a known portal bug?", "For accounts with more than 500 itemised events, the bill was sent manually as a password-protected PDF and the portal bug was escalated.", ["faq-18", "ticket-TK-010", "pdf-page-7"]),
 ("A customer used a large amount of data in a few days and suspects background apps. What should support inspect?", "Review the data usage breakdown for apps consuming data in the background and advise restricting background data; Data Saver can be enabled.", ["faq-1", "faq-21", "ticket-TK-019", "pdf-page-3"]),
 ("A customer's plan renewed at a higher price than expected. What should be checked?", "Check whether the promotional period expired; a resolved case received a one-month goodwill rate extension and advice to check expiry dates.", ["faq-14", "faq-16", "ticket-TK-016", "pdf-page-7"]),
 ("A customer's number port is delayed because it is still active with the old provider. What can block the port?", "An administrative hold due to an outstanding balance with the old provider blocked the port; settle the balance and retry.", ["faq-13", "ticket-TK-018"]),
 ("A customer notices an unauthorised plan downgrade. What security actions are appropriate?", "Treat it as a possible account takeover: use mandatory two-factor authentication for account changes, anomaly detection for unfamiliar devices or geographies, and step-up authentication for high-risk actions.", ["pdf-page-8"]),
]


def main():
    faq = pd.read_csv(FAQ_PATH)
    conn = sqlite3.connect(TICKETS_PATH)
    tickets = pd.read_sql_query("SELECT * FROM tickets_file WHERE lower(status)='resolved' ORDER BY id", conn)
    conn.close()

    rows = []
    # 25 FAQ queries: use the source questions and their source answers as references.
    for _, row in faq.iterrows():
        rows.append({
            "id": f"FAQ-{int(row['id']):03d}",
            "category": "faq",
            "user_input": str(row["question"]),
            "reference": str(row["answer"]),
            "relevant_doc_ids": [f"faq-{row['id']}"]
        })

    # 20 resolved-ticket queries based on the actual ticket descriptions/resolutions.
    for _, row in tickets.iterrows():
        rows.append({
            "id": f"TICKET-{row['TICKET']}",
            "category": "ticket",
            "user_input": f"A customer reports {row['DESCRIPTION']} What was the likely cause and how was it resolved?",
            "reference": str(row["RESOLUTION"]),
            "relevant_doc_ids": [f"ticket-{row['TICKET']}"]
        })

    for i, (question, answer, page) in enumerate(PDF_QA, start=1):
        rows.append({
            "id": f"PDF-{i:03d}",
            "category": "pdf",
            "user_input": question,
            "reference": answer,
            "relevant_doc_ids": [f"pdf-page-{page}"]
        })

    for i, (question, answer, relevant_ids) in enumerate(CROSS_QA, start=1):
        rows.append({
            "id": f"CROSS-{i:03d}",
            "category": "multi_source",
            "user_input": question,
            "reference": answer,
            "relevant_doc_ids": relevant_ids
        })

    if len(rows) != 100:
        raise ValueError(f"Expected exactly 100 questions, got {len(rows)}")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(rows)} questions to {OUTPUT_PATH}")
    print("Counts:", pd.Series([r['category'] for r in rows]).value_counts().to_dict())
    print("IMPORTANT: manually review the questions and relevant_doc_ids before reporting Precision@3.")

if __name__ == "__main__":
    main()
