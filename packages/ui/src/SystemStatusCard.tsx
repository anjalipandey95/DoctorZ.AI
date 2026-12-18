import { Button } from "./components/button";
import { Card, CardContent, CardHeader, CardTitle } from "./components/card";

export interface PingInfo {
  message: string;
  service: string;
  dbOk: boolean;
  serverTime: string;
  requestId: string;
}

interface Props {
  loading: boolean;
  error?: { text: string; requestId?: string };
  result?: PingInfo;
  onRetry: () => void;
}

export function SystemStatusCard({ loading, error, result, onRetry }: Props) {
  if (loading) {
    return (
      <Card role="status" aria-live="polite" className="border-slate-300 bg-slate-50">
        <CardContent className="p-6 text-slate-600">Checking connection…</CardContent>
      </Card>
    );
  }
  if (error) {
    return (
      <Card role="alert" className="border-2 border-red-500 bg-red-50">
        <CardContent className="space-y-3 p-6">
          <p className="font-medium text-red-700">{error.text}</p>
          {error.requestId && (
            <p className="text-xs text-muted-foreground">Request ID: {error.requestId}</p>
          )}
          <Button onClick={onRetry}>Try again</Button>
        </CardContent>
      </Card>
    );
  }
  if (!result) {
    return (
      <Card>
        <CardContent className="p-6">
          No answer yet.{" "}
          <Button variant="link" onClick={onRetry}>
            Try again
          </Button>
        </CardContent>
      </Card>
    );
  }
  return (
    <Card className={result.dbOk ? "border-2 border-green-600 bg-green-50" : "border-2 border-yellow-500 bg-yellow-50"}>
      <CardHeader>
        <CardTitle data-testid="ping-result" className="text-3xl font-bold text-green-800">
          {result.message}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-1 text-sm text-slate-700">
        <p className="font-medium">Database: {result.dbOk ? "OK" : "not reachable"}</p>
        <p>Answered by: {result.service}</p>
        <p>Server time: {new Date(result.serverTime).toLocaleString()}</p>
        <p className="text-xs text-muted-foreground">Request ID: {result.requestId}</p>
      </CardContent>
    </Card>
  );
}