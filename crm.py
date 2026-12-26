"""Loads the synthetic CRM with Salesforce field names. The snapshot day is fixed so answers never move."""
from pathlib import Path
import duckdb
TODAY = "2026-12-22"
D = Path(__file__).parent / "data"

def load():
    c = duckdb.connect()
    c.execute(f"""
    CREATE TABLE Account AS SELECT "PT ID" PT_ID__c, "Account Name" Name, Website, "Billing City" BillingCity,
      "Billing Country" BillingCountry, Employees NumberOfEmployees FROM read_csv('{D}/1 Accounts.csv', header=true);
    CREATE TABLE Opportunity AS SELECT "PT ID" PT_ID__c, "Account PT ID" Account_PT_ID, "Opportunity Name" Name, Type,
      Stage StageName, Amount, "Close Date" CloseDate, "Last Buyer Contact" Last_Buyer_Contact__c,
      "Contract End Date" Contract_End_Date__c, Stage LIKE 'Closed%' IsClosed, Stage = 'Closed Won' IsWon
      FROM read_csv('{D}/2 Opportunities.csv', header=true);
    CREATE TABLE Lead AS SELECT "PT ID" PT_ID__c, "First Name" FirstName, "Last Name" LastName, Email, Company,
      "Lead Source" LeadSource, "Lead Status" Status, "Demo Requested On" Demo_Requested_On__c,
      "First Human Reply" First_Human_Reply__c FROM read_csv('{D}/3 Leads.csv', header=true);""")
    return c
