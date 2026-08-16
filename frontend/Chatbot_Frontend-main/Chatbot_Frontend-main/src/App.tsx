import { FormEvent, useState } from 'react';
import {
  ArrowUp,
  BarChart3,
  BookOpen,
  Braces,
  Check,
  ChevronDown,
  Clock3,
  Copy,
  Database,
  Download,
  FileText,
  LayoutDashboard,
  Menu,
  MessageSquare,
  PanelRight,
  Settings,
  ShieldCheck,
  Sparkles,
  Table2,
  Upload,
} from 'lucide-react';
import { ChatResponse, processQuestion, RetrievalRow } from '@/api/chatApi';

interface ConversationItem {
  role: 'user' | 'assistant';
  content: string;
  response?: ChatResponse;
}

const initialConversation: ConversationItem[] = [
  { role: 'user', content: 'How many bank-only transactions are there?' },
  {
    role: 'assistant',
    content: 'There are 2 bank-only transactions.',
    response: {
      success: true,
      question: '',
      query_type: 'ANALYSIS',
      sql_query:
        "SELECT COUNT(*) AS bank_only_count\nFROM reconciliation_transactions\nWHERE status = 'BANK_ONLY';",
      validation_status: true,
      validation_message: 'The SQL query is valid and safe to execute.',
      final_answer: 'There are 2 bank-only transactions.',
    },
  },
  { role: 'user', content: 'Show me all bank-only transactions' },
  {
    role: 'assistant',
    content: 'Here are the matching records.',
    response: {
      success: true,
      question: '',
      query_type: 'RETRIEVAL',
      sql_query:
        "SELECT * FROM transactions\nWHERE transaction_type = 'BANK_ONLY'\nORDER BY value_date;",
      validation_status: true,
      validation_message: 'The SQL query is valid and safe to execute.',
      final_answer: 'Here are the matching records.',
      results: {
        results: [
          {
            bank_txn_id: 4,
            account_id: 1,
            transaction_reference: 'BNK10004',
            value_date: '2026-08-02',
            description: 'Bank Charges',
            transaction_type: 'DEBIT',
            amount: '2500.00',
            balance_after: '607500.00',
          },
          {
            bank_txn_id: 7,
            account_id: 1,
            transaction_reference: 'BNK10007',
            value_date: '2026-08-04',
            description: 'Interest Received',
            transaction_type: 'CREDIT',
            amount: '3500.00',
            balance_after: '666000.00',
          },
        ],
        page_number: 1,
        page_size: 5,
        total_count: 2,
        total_pages: 1,
        has_next: false,
        has_previous: false,
      },
    },
  },
];

const navItems = [
  { label: 'New Chat', icon: MessageSquare },
  { label: 'Chat History', icon: Clock3 },
  { label: 'Saved Queries', icon: BookOpen },
  { label: 'Data Dictionary', icon: Table2 },
  { label: 'Database Schema', icon: Database },
  { label: 'Upload Data', icon: Upload },
  { label: 'Settings', icon: Settings },
];

function Sidebar({ onNewChat }: { onNewChat: () => void }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-mark">
          <BarChart3 size={19} />
        </span>
        <span>
          Smart<span>Recon AI</span>
        </span>
      </div>

      <div className="brand-subtitle">
        Intelligent Reconciliation
        <br />
        Query Assistant
      </div>

      <div className="sidebar-divider" />

      <nav className="nav-list">
        {navItems.map(({ label, icon: Icon }, index) => (
          <button
            key={label}
            className={`nav-item ${index === 0 ? 'active' : ''}`}
            onClick={index === 0 ? onNewChat : undefined}
          >
            <Icon size={17} />
            <span>{label}</span>
          </button>
        ))}
      </nav>

      <div className="about-card">
        <div className="about-title">About SmartRecon AI</div>
        <p>
          Ask natural language questions about your reconciliation data and get
          instant insights, summaries, and detailed records.
        </p>
      </div>

      <div className="sidebar-footer">
        v1.0.0 <span>•</span> Secure workspace
      </div>
    </aside>
  );
}

function Message({ item }: { item: ConversationItem }) {
  const isUser = item.role === 'user';

  return (
    <article
      className={`message ${
        isUser ? 'user-message' : 'assistant-message'
      }`}
    >
      <div className="message-meta">
        <span className="message-identity">
          {isUser ? (
            'You'
          ) : (
            <>
              <span className="ai-icon">
                <Sparkles size={13} />
              </span>{' '}
              SmartRecon AI
            </>
          )}
        </span>

        <span>10:{isUser ? '31' : '32'} AM</span>
      </div>

      <p>{item.content}</p>

      {!isUser && item.response?.results && (
        <ResultsTable result={item.response.results} />
      )}
    </article>
  );
}

function ResultsTable({
  result,
}: {
  result: NonNullable<ChatResponse['results']>;
}) {
  const columns: Array<{ key: keyof RetrievalRow; label: string }> = [
    { key: 'bank_txn_id', label: 'bank_txn_id' },
    { key: 'account_id', label: 'account_id' },
    {
      key: 'transaction_reference',
      label: 'transaction_reference',
    },
    { key: 'value_date', label: 'value_date' },
    { key: 'description', label: 'description' },
    { key: 'transaction_type', label: 'transaction_type' },
    { key: 'amount', label: 'amount' },
    { key: 'balance_after', label: 'balance_after' },
  ];

  return (
    <div className="results-block">
      <div className="results-heading">
        <span>
          <FileText size={14} /> Results <b>({result.total_count} rows)</b>
        </span>

        <span className="table-actions">
          <Download size={15} />
          <PanelRight size={15} />
        </span>
      </div>

      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column.key}>{column.label}</th>
              ))}
            </tr>
          </thead>

          <tbody>
            {result.results.map((row) => (
              <tr key={row.bank_txn_id}>
                {columns.map((column) => (
                  <td key={column.key}>{row[column.key]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="pagination">
        <span>
          Showing 1 to {result.results.length} of {result.total_count} entries
        </span>

        <div>
          <button disabled>
            <ChevronDown size={14} className="rotate-90" />
            Previous
          </button>

          <span>
            Page {result.page_number} of {result.total_pages}
          </span>

          <button disabled>
            Next <ChevronDown size={14} className="-rotate-90" />
          </button>
        </div>
      </div>
    </div>
  );
}

function QueryDetails({ latest }: { latest?: ChatResponse }) {
  const response = latest ?? initialConversation[3].response!;

  return (
    <aside className="details-panel">
      <section className="info-card">
        <div className="card-title">
          <span className="title-icon">
            <LayoutDashboard size={16} />
          </span>
          Query Details
        </div>

        <div className="detail-row">
          <span>Query Type</span>

          <span
            className={`badge ${
              response.query_type === 'RETRIEVAL'
                ? 'blue-badge'
                : 'green-badge'
            }`}
          >
            {response.query_type}
          </span>
        </div>

        <div className="detail-row">
          <span>Status</span>

          <span className="success-text">
            <Check size={14} /> Success
          </span>
        </div>

        <div className="detail-row">
          <span>Rows Returned</span>

          <b>{response.results?.total_count ?? 2}</b>
        </div>

        <div className="detail-row">
          <span>Validation</span>

          <span className="badge green-badge">
            <Check size={13} /> Valid
          </span>
        </div>
      </section>

      <section className="info-card sql-card">
        <div className="card-title">
          <span className="title-icon">
            <Braces size={16} />
          </span>

          Generated SQL

          <ChevronDown size={16} className="card-chevron" />
        </div>

        <div className="sql-code">
          <pre>{response.sql_query}</pre>
          <Copy size={14} className="copy-icon" />
        </div>
      </section>

      <section className="info-card validation-card">
        <div className="card-title">
          <span className="title-icon">
            <ShieldCheck size={17} />
          </span>

          SQL Validation

          <span className="badge green-badge card-badge">
            <Check size={13} /> Valid
          </span>
        </div>

        <p>{response.validation_message}</p>
      </section>

      <section className="info-card database-card">
        <div className="card-title">
          <span className="title-icon">
            <Database size={17} />
          </span>
          Database
        </div>

        <strong>querymind</strong>
        <span>MySQL</span>

        <div className="mysql-mark">
          <Database size={27} />
        </div>
      </section>
    </aside>
  );
}

function App() {
  const [conversation, setConversation] =
    useState<ConversationItem[]>(initialConversation);

  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);

  const [latest, setLatest] = useState<ChatResponse | undefined>(
    initialConversation[3].response
  );

  const submitQuestion = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    const question = input.trim();

    if (!question || loading) return;

    setInput('');

    setConversation((current) => [
      ...current,
      {
        role: 'user',
        content: question,
      },
      {
        role: 'assistant',
        content: 'Thinking...',
      },
    ]);

    setLoading(true);

    const response = await processQuestion(
                        question,
                        conversationId ?? undefined
                      );

    if(response.conversation_id) {
      setConversationId(response.conversation_id)
    }

    setConversation((current) => [
      ...current.slice(0, -1),
      {
        role: 'assistant',
        content: response.success
          ? response.final_answer
          : "I couldn't process your request.",
        response,
      },
    ]);

    setLatest(response);
    setLoading(false);
  };

  const startNewChat = () => {
    setConversation([]);
    setLatest(undefined);
    setConversationId(null);
  };

  return (
    <div className="app-shell">
      <Sidebar onNewChat={startNewChat} />

      <main className="chat-column">
        <header className="chat-header">
          <button className="mobile-menu">
            <Menu size={18} />
          </button>

          <div>
            <h1>SmartRecon AI Assistant</h1>
            <p>
              Ask questions about your reconciliation data in natural
              language.
            </p>
          </div>

          <div className="header-status">
            <span className="status-dot" /> Connected
          </div>
        </header>

        <div className="conversation-scroll">
          <div className="conversation-content">
            {conversation.length === 0 ? (
              <WelcomeCard />
            ) : (
              conversation.map((item, index) => (
                <Message
                  item={item}
                  key={`${item.role}-${index}`}
                />
              ))
            )}

            {loading && (
              <div className="loading-note">
                <Sparkles size={15} /> Processing your question securely...
              </div>
            )}
          </div>
        </div>

        <form
          className="chat-input-wrap"
          onSubmit={submitQuestion}
        >
          <div className="chat-input">
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask a question about your reconciliation data..."
              aria-label="Ask a question"
            />

            <button
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Send question"
            >
              <ArrowUp size={18} />
            </button>
          </div>
        </form>

        <footer className="chat-footer">
          © 2026 SmartRecon. All rights reserved.
        </footer>
      </main>

      <QueryDetails latest={latest} />
    </div>
  );
}

function WelcomeCard() {
  return (
    <div className="welcome-card">
      <div className="welcome-icon">
        <Sparkles size={21} />
      </div>

      <h2>Welcome to SmartRecon AI</h2>

      <p>
        Ask questions about your reconciliation data using natural language.
      </p>

      <div className="examples-title">Try asking</div>

      <div className="example-grid">
        <span>Show me all bank-only transactions</span>
        <span>How many amount mismatches are there?</span>
        <span>What is the total mismatch amount?</span>
        <span>
          Which client has the highest number of mismatches?
        </span>
      </div>
    </div>
  );
}

export default App;