import { Message } from '../types';
import Plot from 'react-plotly.js';

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  return (
    <div className={`message message-${message.type}`}>
      <div className="message-content">
        <p>{message.content}</p>
        
        {message.sql && (
          <div className="sql-block">
            <strong>SQL:</strong>
            <pre>{message.sql}</pre>
          </div>
        )}
        
        {message.data && message.data.length > 0 && (
          <div className="data-table">
            <table>
              <thead>
                <tr>
                  {Object.keys(message.data[0]).map((key) => (
                    <th key={key}>{key}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {message.data.slice(0, 10).map((row, i) => (
                  <tr key={i}>
                    {Object.values(row).map((val: any, j) => (
                      <td key={j}>{val}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            {message.data.length > 10 && (
              <p style={{ marginTop: '10px', fontSize: '12px', color: '#94a3b8' }}>
                Showing 10 of {message.data.length} rows
              </p>
            )}
          </div>
        )}
        
        {message.charts && message.charts.map((chart, i) => (
          <Plot
            key={i}
            data={chart.data}
            layout={{ ...chart.layout, paper_bgcolor: '#1e293b', plot_bgcolor: '#0f172a' }}
            config={{ responsive: true }}
          />
        ))}
        
        {message.error && (
          <div className="error-message">{message.error}</div>
        )}
      </div>
    </div>
  );
}
