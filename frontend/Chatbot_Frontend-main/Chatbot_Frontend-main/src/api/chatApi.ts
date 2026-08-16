export type QueryType = 'ANALYSIS' | 'RETRIEVAL';

export interface RetrievalRow {
  bank_txn_id: number;
  account_id: number;
  transaction_reference: string;
  value_date: string;
  description: string;
  transaction_type: string;
  amount: string;
  balance_after: string;
}

export interface RetrievalResult {
  results: RetrievalRow[];
  page_number: number;
  page_size: number;
  total_count: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface ChatResponse {
  success: boolean;
  question: string;
  query_type: QueryType;
  sql_query: string;
  validation_status: boolean;
  validation_message: string;
  results?: RetrievalResult;
  final_answer: string;
  conversation_id?: string;
}

const retrievalRows: RetrievalRow[] = [
  { bank_txn_id: 4, account_id: 1, transaction_reference: 'BNK10004', value_date: '2026-08-02', description: 'Bank Charges', transaction_type: 'DEBIT', amount: '2500.00', balance_after: '607500.00' },
  { bank_txn_id: 7, account_id: 1, transaction_reference: 'BNK10007', value_date: '2026-08-04', description: 'Interest Received', transaction_type: 'CREDIT', amount: '3500.00', balance_after: '666000.00' },
];

const mockResponse = (question: string): ChatResponse => {
  const retrieval = /show|list|which records|transactions/i.test(question);
  return {
    success: true,
    question,
    query_type: retrieval ? 'RETRIEVAL' : 'ANALYSIS',
    sql_query: retrieval
      ? "SELECT * FROM transactions\nWHERE transaction_type = 'BANK_ONLY'\nORDER BY value_date;"
      : "SELECT COUNT(*) AS bank_only_count\nFROM reconciliation_transactions\nWHERE status = 'BANK_ONLY';",
    validation_status: true,
    validation_message: 'The SQL query is valid and safe to execute.',
    final_answer: retrieval ? 'Here are the matching records.' : 'There are 2 bank-only transactions.',
    results: retrieval ? { results: retrievalRows, page_number: 1, page_size: 5, total_count: 2, total_pages: 1, has_next: false, has_previous: false } : undefined,
  };
};

export async function processQuestion(question: string, conversationId?: string): Promise<ChatResponse> {
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question,
        conversation_id: conversationId
      }),
    });
    if (response.ok) return (await response.json()) as ChatResponse;
  } catch {
    return new Promise((resolve) => window.setTimeout(() => resolve(mockResponse(question)), 500));
  }
  return new Promise((resolve) => window.setTimeout(() => resolve(mockResponse(question)), 500));
}
