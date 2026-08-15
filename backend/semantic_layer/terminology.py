BUSINESS_TERMINOLOGY = {
    "reconciliation_status": {
        "matched": {
            "database_value": "MATCHED",
            "meaning": "Bank and ledger transactions were successfully reconciled."
        },
        "bank_only": {
            "database_value": "BANK_ONLY",
            "meaning": "Transaction exists on the bank side but does not have a matching ledger transaction."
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

    "reconciliation_issue": {
        "meaning": "A reconciliation result that indicates an exception or unsuccessful reconciliation.",
        "business_rule": "Reconciliation issues include BANK_ONLY, LEDGER_ONLY, AMOUNT_MISMATCH, and DATE_MISMATCH. Exclude MATCHED."
    },
    
    "transaction_terms": {
        "bank_transaction": {
            "table": "bank_transactions",
            "meaning": "A transaction recorded by the bank.",
            "business_rule": "When the user explicitly refers to a bank transaction, use the bank_transactions table."
        },

        "ledger_transaction": {
            "table": "ledger_transactions",
            "meaning": "A transaction recorded in the internal ledger.",
            "business_rule": "When the user explicitly refers to a ledger transaction, use the ledger_transactions table."
        },

        "debit_bank_transaction": {
            "table": "bank_transactions",
            "column": "transaction_type",
            "database_value": "DEBIT",
            "meaning": "A debit transaction recorded by the bank.",
            "business_rule": "Use bank_transactions.transaction_type = 'DEBIT'."
        },

        "credit_bank_transaction": {
            "table": "bank_transactions",
            "column": "transaction_type",
            "database_value": "CREDIT",
            "meaning": "A credit transaction recorded by the bank.",
            "business_rule": "Use bank_transactions.transaction_type = 'CREDIT'."
        },

        "debit_ledger_transaction": {
            "table": "ledger_transactions",
            "column": "debit_credit",
            "database_value": "DEBIT",
            "meaning": "A debit transaction recorded in the ledger.",
            "business_rule": "Use ledger_transactions.debit_credit = 'DEBIT'."
        },

        "credit_ledger_transaction": {
            "table": "ledger_transactions",
            "column": "debit_credit",
            "database_value": "CREDIT",
            "meaning": "A credit transaction recorded in the ledger.",
            "business_rule": "Use ledger_transactions.debit_credit = 'CREDIT'."
        },

        "bank_transaction_amount": {
            "table": "bank_transactions",
            "column": "amount",
            "meaning": "The monetary amount of a bank transaction."
        },

        "ledger_transaction_amount": {
            "table": "ledger_transactions",
            "column": "amount",
            "meaning": "The monetary amount of a ledger transaction."
        },

        "bank_transaction_date": {
            "table": "bank_transactions",
            "column": "transaction_date",
            "meaning": "The date on which the bank transaction occurred."
        },

        "bank_value_date": {
            "table": "bank_transactions",
            "column": "value_date",
            "meaning": "The value date associated with the bank transaction."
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

    "amount_terms": {
        "amount_above": {
            "meaning": "The transaction amount is greater than the specified amount.",
            "business_rule": "Use the appropriate transaction amount column with the > operator."
        },

        "amount_below": {
            "meaning": "The transaction amount is less than the specified amount.",
            "business_rule": "Use the appropriate transaction amount column with the < operator."
        },

        "amount_at_least": {
            "meaning": "The transaction amount is greater than or equal to the specified amount.",
            "business_rule": "Use the appropriate transaction amount column with the >= operator."
        },

        "amount_at_most": {
            "meaning": "The transaction amount is less than or equal to the specified amount.",
            "business_rule": "Use the appropriate transaction amount column with the <= operator."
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
    },

    "aggregation_terms": {
        "highest_by_account": {
            "meaning": "Find the bank account with the greatest total value of the specified metric.",
            "business_rule": "When asking for the highest mismatch amount by account, SUM(reconciliation_matches.difference_amount), GROUP BY the account, ORDER BY the summed value DESC, and return the highest account."
        },

        "highest_by_client": {
            "meaning": "Find the client with the greatest total count or value of the specified metric.",
            "business_rule": "When asking which client has the most reconciliation issues, group the relevant reconciliation records by client and order the aggregated result in descending order."
        }
    }, 

    "date_terms": {
        "transaction_date": {
            "meaning": "The date on which the transaction occurred.",
            "business_rule": "For bank transactions, use bank_transactions.transaction_date unless the user explicitly refers to value date."
        },

        "value_date": {
            "meaning": "The value date associated with a bank transaction.",
            "business_rule": "Use bank_transactions.value_date when the user explicitly refers to value date."
        },

        "month_filter": {
            "meaning": "A request to filter transactions to a specific calendar month.",
            "business_rule": "Use the appropriate date column and include the complete calendar month as the filter range."
        }
    },
}