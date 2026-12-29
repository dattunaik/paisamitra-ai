# PaisaMitra 3.1 | Local walkthrough

**Dattu Naik Mudavath · Senior Data Scientist**

Extract to a new folder. Run Start-Demo.cmd with Python 3.11 installed. Open the printed URL in a private window. The port changes between runs.

## Can Kabir buy a phone?

1. Select Kabir. His lowest projected funds are ₹12,500. Subtract the protected ₹5,000 and the forecast leaves ₹7,500 for new purchases. The ₹11,000 phone exceeds this by ₹3,500.
2. Enter ₹2,000. Save a comparison and confirm. The limit stays at ₹7,500.
3. Review and confirm a reservation. The limit drops to ₹5,500. A reservation is a planning entry. No bank funds move.
4. Open Calendar to inspect costs, Budget setup for assumptions and Spending insights for recorded expenses. The daily limit and the payday projection cover different periods.
5. Switch theme, open the mobile menu on a narrow screen or switch demos to explore another budget.

## Local operation

The demo isolates fictional records in SQLite and disables external services. Start-PaisaMitra.cmd starts the regular local app. Use a separate fictional login and optional test credentials there. Never commit .env or private_data. See [3.0 configuration notes](LOCAL-3.md) for provider setup and limitations. The shared sidebar and Overview purchase planner replace the earlier navigation.

For a standalone preview no updater is needed. The optional Update-Project.py targets a clean modular 2.0 Git checkout. Keep the extracted directory outside that checkout and back up local data before upgrading. Review the diff before committing.
