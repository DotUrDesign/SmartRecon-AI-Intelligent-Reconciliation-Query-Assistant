BUSINESS_TERMINOLOGY = {
    "reconciliation_status": {
        "matched": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "MATCHED",
            "meaning": "Bank and ledger transactions were successfully reconciled.",
            "business_rule": "Use reconciliation_matches.match_status to filter MATCHED. Never use match_type for reconciliation status."
        },

        "bank_only": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "BANK_ONLY",
            "meaning": "Transaction exists on the bank side but does not have a matching ledger transaction.",
            "business_rule": "Use reconciliation_matches.match_status = 'BANK_ONLY'. Never use match_type for BANK_ONLY."
        },

        "ledger_only": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "LEDGER_ONLY",
            "meaning": "Transaction exists on the ledger side but does not have a matching bank transaction.",
            "business_rule": "Use reconciliation_matches.match_status = 'LEDGER_ONLY'. Never use match_type for LEDGER_ONLY."
        },

        "amount_mismatch": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "AMOUNT_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their amounts are different.",
            "business_rule": "Use reconciliation_matches.match_status = 'AMOUNT_MISMATCH'. Never use match_type for AMOUNT_MISMATCH."
        },

        "date_mismatch": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "DATE_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their transaction dates are different.",
            "business_rule": "Use reconciliation_matches.match_status = 'DATE_MISMATCH'. Never use match_type for DATE_MISMATCH."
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
            "business_rule": (
                "When the user asks for mismatch amount or total mismatch amount, "
                "use reconciliation_matches.difference_amount. "
                "For amount mismatch records, use "
                "reconciliation_matches.match_status = 'AMOUNT_MISMATCH'. "
                "Never use a column named mismatch_amount."
            )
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
            "meaning": "Find the bank account with the greatest total value or count of the specified reconciliation metric.",
            "business_rule": (
                "When asking for the highest mismatch amount by account, "
                "use SUM(reconciliation_matches.difference_amount), "
                "GROUP BY reconciliation_matches.account_id, "
                "ORDER BY the aggregated value DESC, "
                "and return the highest account. "
                "When bank account details are required, join "
                "reconciliation_matches.account_id = bank_accounts.account_id."
            )
        },

        "highest_by_client": {
            "meaning": "Find the client with the greatest total count or value of the specified reconciliation metric.",
            "business_rule": (
                "When asking which client has the most reconciliation issues or the highest "
                "reconciliation metric, connect reconciliation_matches to bank_accounts using "
                "reconciliation_matches.account_id = bank_accounts.account_id, then connect "
                "bank_accounts to clients using bank_accounts.client_id = clients.client_id. "
                "Group the relevant reconciliation records by client, aggregate the requested "
                "count or value, order the aggregated result in descending order, "
                "and return the highest client."
            )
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

    "reconciliation_relationships": {
        "bank_transaction_link": {
            "from_table": "reconciliation_matches",
            "from_column": "bank_txn_id",
            "to_table": "bank_transactions",
            "to_column": "bank_txn_id",
            "meaning": "Links a reconciliation record to its corresponding bank transaction.",
            "business_rule": (
                "Use reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id "
                "when bank transaction details are required. "
                "This relationship is required for BANK_ONLY retrieval and may also be used "
                "for MATCHED, AMOUNT_MISMATCH, and DATE_MISMATCH records."
            )
        },

        "ledger_transaction_link": {
            "from_table": "reconciliation_matches",
            "from_column": "ledger_txn_id",
            "to_table": "ledger_transactions",
            "to_column": "ledger_txn_id",
            "meaning": "Links a reconciliation record to its corresponding ledger transaction.",
            "business_rule": (
                "Use reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id "
                "when ledger transaction details are required. "
                "This relationship is required for LEDGER_ONLY retrieval and may also be used "
                "for MATCHED, AMOUNT_MISMATCH, and DATE_MISMATCH records."
            )
        },

        "client_account_link": {
            "from_table": "bank_accounts",
            "from_column": "client_id",
            "to_table": "clients",
            "to_column": "client_id",
            "meaning": "Links a bank account to its client.",
            "business_rule": (
                "Use bank_accounts.client_id = clients.client_id "
                "when client information is required."
            )
        },

        "reconciliation_account_link": {
            "from_table": "reconciliation_matches",
            "from_column": "account_id",
            "to_table": "bank_accounts",
            "to_column": "account_id",
            "meaning": "Links a reconciliation result to a bank account.",
            "business_rule": (
                "Use reconciliation_matches.account_id = bank_accounts.account_id "
                "when bank account information is required. "
                "This relationship can be used to connect reconciliation results "
                "to client information through bank_accounts.client_id = clients.client_id."
            )
        }
    },

    "reconciliation_retrieval_rules": {
        "bank_only": {
            "status": "BANK_ONLY",
            "meaning": "A transaction exists on the bank side but has no matching ledger transaction.",
            "retrieval_rule": (
                "For BANK_ONLY retrieval, query bank_transactions through "
                "reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id. "
                "Do NOT JOIN ledger_transactions. "
                "Do NOT require reconciliation_matches.ledger_txn_id. "
                "The ledger-side transaction does not exist for BANK_ONLY records."
            )
        },

        "ledger_only": {
            "status": "LEDGER_ONLY",
            "meaning": "A transaction exists on the ledger side but has no matching bank transaction.",
            "retrieval_rule": (
                "For LEDGER_ONLY retrieval, query ledger_transactions through "
                "reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id. "
                "Do NOT JOIN bank_transactions. "
                "Do NOT require reconciliation_matches.bank_txn_id. "
                "The bank-side transaction does not exist for LEDGER_ONLY records."
            )
        },

        "amount_mismatch": {
            "status": "AMOUNT_MISMATCH",
            "meaning": "A bank transaction and ledger transaction are matched, but their amounts differ.",
            "retrieval_rule": (
                "When retrieving AMOUNT_MISMATCH transactions, both bank_transactions "
                "and ledger_transactions may be joined through their respective transaction IDs "
                "because both sides of the reconciliation record exist."
            )
        },

        "date_mismatch": {
            "status": "DATE_MISMATCH",
            "meaning": "A bank transaction and ledger transaction are matched, but their transaction dates differ.",
            "retrieval_rule": (
                "When retrieving DATE_MISMATCH transactions, both bank_transactions "
                "and ledger_transactions may be joined through their respective transaction IDs "
                "because both sides of the reconciliation record exist."
            )
        },

        "matched": {
            "status": "MATCHED",
            "meaning": "A bank transaction and ledger transaction were successfully reconciled.",
            "retrieval_rule": (
                "When retrieving MATCHED transactions, both bank_transactions "
                "and ledger_transactions may be joined through their respective transaction IDs "
                "because both sides of the reconciliation record exist."
            )
        }
    }
}