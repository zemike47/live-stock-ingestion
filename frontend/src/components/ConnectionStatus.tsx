import type { ConnectionStatus as ConnectionState } from "../types/stock";

interface ConnectionStatusProps {
  status: ConnectionState;
}

function ConnectionStatus({ status }: ConnectionStatusProps) {
  const labels: Record<ConnectionState, string> = {
    connecting: "Connecting",
    connected: "Live connection",
    disconnected: "Disconnected",
  };

  return (
    <div className={`connection-status ${status}`}>
      <span className="status-indicator" />
      {labels[status]}
    </div>
  );
}

export default ConnectionStatus;
