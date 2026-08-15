BUSINESS_TERMINOLOGY = {
    "reconciliation_status": {
        "matched": {
            "database_value": "MATCHED",
            "meaning": "Bank and ledger transactions were successfully reconciled."
        },
        "bank_only": {
            "database_value": "BANK_ONLY",
            "meaning": "Transaction exists on the bank side but does not have a matching bank transaction."
        },
        "ledger_only": {
            "database_value": "LEDGER_ONLY",
            "meaning": "Transaction exists on the ledger side but does not have a matching bank transaction."
        },
        "amount_mismatch": {
            "database_value": "AMOUNT_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their amounts are different."
        },
        "date_mismatch": {
            "database_value": "DATE_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their transaction dates are different."
        }
    },
    
    "transaction_terms": {
        "bank_transaction": {
            "table": "bank_transactions",
            "meaning": "A transaction recorded by the bank."
        },
        "ledger_transaction": {
            "table": "ledger_transactions",
            "meaning": "A transaction recorded in the internal ledger."
        },
        "credit": {
            "bank_value": "CREDIT",
            "ledger_value": "CREDIT",
            "meaning": "A credit transaction."
        },
        "debit": {
            "bank_value": "DEBIT",
            "ledger_value": "DEBIT",
            "meaning": "A debit transaction."
        },
        "transaction_amount": {
            "bank_column": "bank_transactions.amount",
            "ledger_column": "ledger_transactions.amount",
            "meaning": "The monetary amount of a transaction."
        }
    },

    "business_entities": {
        "client": {
            "table": "clients",
            "key": "client_id",
            "name_column": "client_name"
        },
        "bank_account": {
            "table": "bank_accounts",
            "key": "account_id",
            "client_key": "client_id"
        },
        "bank": {
            "table": "bank_accounts",
            "column": "bank_name"
        },
        "branch": {
            "table": "bank_accounts",
            "column": "branch_name"
        }
    },

    "reconciliation_terms": {
        "mismatch_amount": {
            "table": "reconciliation_matches",
            "column": "difference_amount",
            "meaning": "The monetary difference between the bank and ledger transaction amounts for amount mismatches.",
            "business_rule": "Use only records where match_status = 'AMOUNT_MISMATCH'."
        },
        "matched_amount": {
            "table": "reconciliation_matches",
            "column": "matched_amount",
            "meaning": "The amount successfully matched during reconciliation."
        },
        "reconciliation_date": {
            "table": "reconciliation_matches",
            "column": "reconciliation_date",
            "meaning": "The date on which the reconciliation result was recorded."
        },
        "match_type": {
            "table": "reconciliation_matches",
            "column": "match_type",
            "meaning": "The type or method of reconciliation matching."
        }
    },

    "configuration_terms": {
        "reconciliation_type": {
            "table": "reconciliation_config",
            "column": "recon_type"
        },
        "reconciliation_frequency": {
            "table": "reconciliation_config",
            "column": "recon_frequency"
        },
        "tolerance_amount": {
            "table": "reconciliation_config",
            "column": "tolerance_amount",
            "meaning": "Allowed amount difference during reconciliation."
        }
    }
}