// Shared response shapes, mirroring backend/app/resources (see API_DOCUMENTATION.md)

export type Role = 'admin' | 'officer' | 'auditor' | 'member';

export interface AuthUser {
  id: number;
  email: string;
  roles: Role[];
  status: string;
  member_id: number | null;
  full_name: string | null;
  must_change_password?: boolean;
}

export interface LoginResponse {
  access_token: string;
  user: AuthUser;
}

export interface MonthlyTrendPoint {
  month: string; // "YYYY-MM"
  employee?: string;
  employer?: string;
  total?: string;
  [key: string]: string | undefined;
}

export interface AdminDashboard {
  role: 'admin';
  members: { total: number; active: number; inactive: number };
  users: { total: number; active: number };
  employers: number;
  totals: { employee_contributions: string; employer_contributions: string; total_assets: string };
  monthly_trend: MonthlyTrendPoint[];
  recent_activity: Array<{
    timestamp: string;
    user_email: string | null;
    action: string;
    entity_type: string;
    entity_id: number | null;
  }>;
}

export interface OfficerDashboard {
  role: 'officer';
  member_stats: {
    by_status: Record<string, number>;
    total: number;
    registrations_by_month: Array<{ month: string; count: number }>;
  };
  pending_contributions: { count: number; items: any[] };
  contribution_summary: {
    period: string;
    verified_count: number;
    employee_total: string;
    employer_total: string;
    pending_count: number;
    members_missing: number;
  };
  recent_transactions: any[];
}

export interface AuditorDashboard {
  role: 'auditor';
  transaction_summary: Array<{ type: string; count: number; total: string }>;
  contribution_status: Array<{ status: string; count: number; total: string }>;
  reconciliation: {
    verified_total: string;
    ledger_total: string;
    difference: string;
    unposted_verified_count: number;
    orphan_transaction_count: number;
    is_balanced: boolean;
    [key: string]: any;
  };
  audit_activity_30d: Array<{ action: string; count: number }>;
  recent_reports: Array<{ id: number; type: string; generated_at: string }>;
  monthly_trend: MonthlyTrendPoint[];
}

export interface MemberDashboard {
  role: 'member';
  profile: { full_name: string; membership_number: string; status: string; account_number: string };
  balance: string;
  employee_total: string;
  employer_total: string;
  pending_count: number;
  contribution_history: MonthlyTrendPoint[];
  recent_activity: any[];
  retirement_estimate: {
    is_simulation: boolean;
    projected_balance: string;
    estimated_monthly_benefit: string;
    years_to_retirement: number;
    assumed_annual_return: string;
    disclaimer: string;
  } | null;
}

export type DashboardResponse = AdminDashboard | OfficerDashboard | AuditorDashboard | MemberDashboard;

export interface ApiError {
  message: string;
  errors?: Record<string, string>;
}

export interface Paginated<T> {
  items: T[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
}

export interface Member {
  id: number;
  membership_number: string;
  first_name: string;
  last_name: string;
  full_name: string;
  dob: string;
  national_id: string;
  email: string | null;
  phone: string | null;
  job_title: string | null;
  monthly_salary: string | null;
  employment_start_date: string | null;
  status: 'active' | 'inactive' | 'retired' | 'deceased';
  employer_id: number | null;
  employer_name: string | null;
  registered_on: string;
  account_number: string | null;
}

export interface MemberAccount {
  account_number: string;
  status: string;
  opened_on: string;
  balance: string;
  employee_total: string;
  employer_total: string;
  adjustment_total: string;
  basis: string;
}

export interface Contribution {
  id: number;
  reference_code: string;
  account_id: number;
  member_id: number;
  member_name: string;
  membership_number: string;
  employer_id: number | null;
  contribution_date: string;
  period_start: string;
  period_end: string;
  employee_amount: string;
  employer_amount: string;
  total_amount: string;
  status: 'pending' | 'verified' | 'rejected';
  recorded_by: number;
  verified_by: number | null;
  verified_at: string | null;
  rejection_reason: string | null;
}

// GET /contributions/missing?year=&month= (paginated list of members with no record that month)
export interface MissingForPeriodResponse extends Paginated<{
  member_id: number; membership_number: string; full_name: string; employer: string | null;
}> {}

// GET /members/{id}/missing-contributions?from=&to= (one member's gap list, not paginated)
export interface MemberMissingResponse {
  member_id: number;
  from: string;
  to: string;
  missing: string[];
}

// POST /calculator/project, GET /calculator/history (see services/projection_service.py)
export interface ProjectionResponse {
  member_id: number;
  saved_id?: number;
  inputs: Record<string, string>;
  results: {
    projected_balance: string;
    estimated_monthly_benefit: string;
    total_future_contributions: string;
    employee_future_contributions: string;
    employer_future_contributions: string;
    investment_growth: string;
  };
  schedule: Array<{ year: number; balance: string; total_contributed: string; growth: string }>;
  explanation: string[];
  disclaimer: string;
  is_simulation: true;
}

export interface ProjectionHistoryItem {
  id: number;
  as_of_date: string;
  years_to_retirement: number;
  assumed_annual_return: string;
  projected_balance: string;
  estimated_monthly_benefit: string;
  created_at: string;
}

// GET /rules, PATCH /rules/{key}
export interface PensionRule {
  key: string;
  value: string;
  description: string | null;
  updated_at: string | null;
  min: string;
  max: string;
}

// GET /audit-logs
export interface AuditLogEntry {
  id: number;
  timestamp: string;
  user_id: number | null;
  user_email: string | null;
  action: string;
  entity_type: string | null;
  entity_id: number | null;
  details: Record<string, unknown> | null;
  ip_address: string | null;
}

// GET/POST /users, PATCH /users/{id}
export interface AdminUser {
  id: number;
  email: string;
  roles: Role[];
  status: 'active' | 'disabled';
  last_login_at: string | null;
  created_at: string | null;
}

// GET /reports/{type}?format=json
export interface ReportColumn {
  key: string;
  label: string;
  kind: string;
}

export interface ReportResponse {
  title: string;
  subtitle: string | null;
  summary: Record<string, unknown> | null;
  notes: string[] | null;
  columns: ReportColumn[];
  rows: Array<Record<string, unknown>>;
}

// POST /ai/chat
export interface AiChatResponse {
  session_id: string;
  reply: string;
  answer_type: string;
  label: string;
  provider: string;
}

// GET/POST /employers, PATCH /employers/{id} (officer only — admin lacks employers:read)
export interface Employer {
  id: number;
  name: string;
  registration_number: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  address: string | null;
  status: 'active' | 'inactive';
  member_count: number;
}

export interface AiConversationMessage {
  role: 'user' | 'assistant';
  content: string;
  answer_type?: string | null;
  created_at: string;
}

export interface Beneficiary {
  id: number;
  member_id: number;
  full_name: string;
  relationship: string;
  dob: string | null;
  phone: string | null;
  share_percent: string;
  is_active: boolean;
}

export interface BeneficiaryList {
  items: Beneficiary[];
  total_percent: string;
  complete: boolean;
}

export interface BenefitClaim {
  id: number;
  reference: string;
  claim_type: 'retirement' | 'death';
  status: 'pending' | 'approved' | 'rejected';
  member_id: number;
  member_name: string;
  membership_number: string;
  gross_amount: string | null;
  requested_at: string;
  decided_at: string | null;
  rejection_reason: string | null;
  payouts: { payee_name: string; share_percent: string; amount: string }[];
}

export interface InterestRun {
  period: string;
  rate: string;
  accounts: number;
  already_credited: number;
  total: string;
  dry_run: boolean;
}
