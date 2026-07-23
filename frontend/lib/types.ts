export type PublicNeed = {
  publicCode: string;
  category: string;
  urgency: "Routine" | "Soon" | "Urgent";
  area: string;
  summary: string;
  description: string;
  costMin: number;
  costMax: number;
  currency: string;
  verifiedAt: string;
};

export type ImpactSummary = {
  openNeeds: number;
  fulfilledThisWeek: number;
  activeVolunteers: number;
  averageVerificationMinutes: number;
  completionRate: number;
};
