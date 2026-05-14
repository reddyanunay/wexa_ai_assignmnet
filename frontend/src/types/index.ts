export type OrgRole = "owner" | "admin" | "analyst" | "viewer";

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
}

export interface OrgMember {
  id: string;
  user_id: string;
  role: OrgRole;
}

export type WidgetType = "line" | "bar" | "pie" | "kpi" | "table";

export interface Widget {
  id: string;
  dashboard_id: string;
  title: string;
  widget_type: WidgetType;
  query_config: Record<string, unknown>;
  layout: { x: number; y: number; w: number; h: number };
  display_options: Record<string, unknown>;
}

export interface Dashboard {
  id: string;
  org_id: string;
  name: string;
  description: string | null;
  is_public: boolean;
  public_token: string | null;
  refresh_interval: number | null;
  widgets: Widget[];
}

export type AlertStatus = "active" | "triggered" | "resolved" | "muted";

export interface Alert {
  id: string;
  org_id: string;
  name: string;
  query_config: Record<string, unknown>;
  condition: string;
  threshold: number;
  duration_minutes: number;
  status: AlertStatus;
  notification_config: Record<string, unknown>;
}

export interface AlertHistoryEvent {
  id: string;
  alert_id: string;
  status: AlertStatus;
  triggered_value: number | null;
  message: string | null;
}

export interface ApiKey {
  id: string;
  name: string;
  key_prefix: string;
  is_active: boolean;
}

export interface ApiKeyCreated extends ApiKey {
  raw_key: string;
}

export interface EventRecord {
  id: string;
  name: string;
  timestamp: string;
  distinct_id: string | null;
  source: string;
  properties: Record<string, unknown>;
}
