BUSINESS_TERMINOLOGY = {

    "reconciliation_status": {

        "matched": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "MATCHED",
            "meaning": "Bank and ledger transactions were successfully reconciled."
        },

        "bank_only": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "BANK_ONLY",
            "meaning": "A transaction exists on the bank side but does not have a matching ledger transaction."
        },

        "ledger_only": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "LEDGER_ONLY",
            "meaning": "A transaction exists on the ledger side but does not have a matching bank transaction."
        },

        "amount_mismatch": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "AMOUNT_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their amounts are different."
        },

        "date_mismatch": {
            "table": "reconciliation_matches",
            "column": "match_status",
            "database_value": "DATE_MISMATCH",
            "meaning": "Bank and ledger transactions are matched but their transaction dates are different."
        },

        "status_rule": {
            "meaning": "Reconciliation statuses describe the reconciliation result.",
            "business_rule": (
                "Always filter reconciliation statuses using "
                "reconciliation_matches.match_status. "
                "Never use match_type to filter reconciliation statuses."
            )
        }
    },


    "reconciliation_issue": {
        "meaning": "A reconciliation result that represents an exception or unsuccessful reconciliation.",
        "business_rule": (
            "Reconciliation issues include BANK_ONLY, LEDGER_ONLY, "
            "AMOUNT_MISMATCH, and DATE_MISMATCH. "
            "MATCHED is not a reconciliation issue."
        )
    },


    "transaction_terms": {

        "bank_transaction": {
            "table": "bank_transactions",
            "meaning": "A transaction recorded by the bank.",
            "business_rule": (
                "When the user explicitly refers to a bank transaction, "
                "use bank_transactions."
            )
        },

        "ledger_transaction": {
            "table": "ledger_transactions",
            "meaning": "A transaction recorded in the internal ledger.",
            "business_rule": (
                "When the user explicitly refers to a ledger transaction, "
                "use ledger_transactions."
            )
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
            "meaning": "The value date associated with a bank transaction."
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
            "business_rule": (
                "Use the appropriate transaction amount column with the > operator."
            )
        },

        "amount_below": {
            "meaning": "The transaction amount is less than the specified amount.",
            "business_rule": (
                "Use the appropriate transaction amount column with the < operator."
            )
        },

        "amount_at_least": {
            "meaning": "The transaction amount is greater than or equal to the specified amount.",
            "business_rule": (
                "Use the appropriate transaction amount column with the >= operator."
            )
        },

        "amount_at_most": {
            "meaning": "The transaction amount is less than or equal to the specified amount.",
            "business_rule": (
                "Use the appropriate transaction amount column with the <= operator."
            )
        }
    },


    "reconciliation_terms": {

        "mismatch_amount": {
            "table": "reconciliation_matches",
            "column": "difference_amount",
            "meaning": (
                "The monetary difference between bank and ledger transaction "
                "amounts for amount mismatches."
            ),
            "business_rule": (
                "When the user asks for mismatch amount or total mismatch amount, "
                "use reconciliation_matches.difference_amount and filter "
                "AMOUNT_MISMATCH records using reconciliation_matches.match_status."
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
            "meaning": "The type or method of reconciliation matching.",
            "business_rule": (
                "match_type is not a reconciliation status and must not be "
                "used to filter BANK_ONLY, LEDGER_ONLY, MATCHED, "
                "AMOUNT_MISMATCH, or DATE_MISMATCH."
            )
        }
    },


    "date_terms": {

        "transaction_date": {
            "meaning": "The date on which the transaction occurred.",
            "business_rule": (
                "For bank transactions, use bank_transactions.transaction_date "
                "unless the user explicitly refers to value date."
            )
        },

        "value_date": {
            "meaning": "The value date associated with a bank transaction.",
            "business_rule": (
                "Use bank_transactions.value_date when the user explicitly "
                "refers to value date."
            )
        },

        "month_filter": {
            "meaning": "A request to filter transactions to a specific calendar month.",
            "business_rule": (
                "Use the appropriate transaction date column and include "
                "the complete calendar month as the filter range."
            )
        }
    },


    "reconciliation_relationships": {

        "bank_transaction_link": {
            "from_table": "reconciliation_matches",
            "from_column": "bank_txn_id",
            "to_table": "bank_transactions",
            "to_column": "bank_txn_id",
            "meaning": "Links a reconciliation record to its corresponding bank transaction."
        },

        "ledger_transaction_link": {
            "from_table": "reconciliation_matches",
            "from_column": "ledger_txn_id",
            "to_table": "ledger_transactions",
            "to_column": "ledger_txn_id",
            "meaning": "Links a reconciliation record to its corresponding ledger transaction."
        },

        "reconciliation_account_link": {
            "from_table": "reconciliation_matches",
            "from_column": "account_id",
            "to_table": "bank_accounts",
            "to_column": "account_id",
            "meaning": "Links a reconciliation result to a bank account."
        },

        "client_account_link": {
            "from_table": "bank_accounts",
            "from_column": "client_id",
            "to_table": "clients",
            "to_column": "client_id",
            "meaning": "Links a bank account to its client."
        }
    },


    "reconciliation_retrieval_rules": {

        "bank_only": {
            "status": "BANK_ONLY",
            "business_rule": (
                "For BANK_ONLY retrieval, use the bank transaction relationship "
                "through reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id. "
                "Do not require a ledger transaction or join ledger_transactions."
            )
        },

        "ledger_only": {
            "status": "LEDGER_ONLY",
            "business_rule": (
                "For LEDGER_ONLY retrieval, use the ledger transaction relationship "
                "through reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id. "
                "Do not require a bank transaction or join bank_transactions."
            )
        },

        "matched_records": {
            "status": "MATCHED",
            "business_rule": (
                "MATCHED records have both bank and ledger transactions, "
                "so either side may be joined when its details are required."
            )
        },

        "amount_mismatch_records": {
            "status": "AMOUNT_MISMATCH",
            "business_rule": (
                "AMOUNT_MISMATCH records have both bank and ledger transactions, "
                "so either or both sides may be joined when their details are required."
            )
        },

        "date_mismatch_records": {
            "status": "DATE_MISMATCH",
            "business_rule": (
                "DATE_MISMATCH records have both bank and ledger transactions, "
                "so either or both sides may be joined when their details are required."
            )
        }
    },


    "aggregation_terms": {

        "highest_by_account": {
            "meaning": "Find the bank account with the greatest aggregated reconciliation metric.",
            "business_rule": (
                "For highest mismatch amount by account, use "
                "SUM(reconciliation_matches.difference_amount), "
                "GROUP BY reconciliation_matches.account_id, "
                "ORDER BY the aggregated value DESC, and return the highest account."
            )
        },

        "highest_by_client": {
            "meaning": "Find the client with the greatest aggregated reconciliation metric.",
            "business_rule": (
                "Connect reconciliation_matches to bank_accounts using "
                "reconciliation_matches.account_id = bank_accounts.account_id, "
                "then connect bank_accounts to clients using "
                "bank_accounts.client_id = clients.client_id. "
                "Group by client, aggregate the requested metric, "
                "order by the aggregate DESC, and return the highest client."
            )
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