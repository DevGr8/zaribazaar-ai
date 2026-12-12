export const ROLE_POLICIES = {
  'Operations Lead': {
    label: 'Operations Lead (Jaipur)',
    summary: 'Full operational access: dataset upload, pipeline execution, human review, reply approval & XLSX export (Prompt Lab read-only).',
    tabs: ['dashboard', 'reviews', 'analysis', 'human-review', 'analytics', 'replies', 'validation'],
    canEditData: true,
    canRunPipeline: true,
    canReviewHuman: true,
    canApproveReplies: true,
    canEditPrompts: false,
    canViewPrompts: true,
    canExportXlsx: true,
  },
  'QA Reviewer': {
    label: 'QA Reviewer (Human-in-the-Loop)',
    summary: 'Auditing & oversight access: verify low-confidence cases in Human Review, approve/edit customer replies, and inspect insights.',
    tabs: ['dashboard', 'human-review', 'replies', 'analytics', 'validation'],
    canEditData: false,
    canRunPipeline: false,
    canReviewHuman: true,
    canApproveReplies: true,
    canEditPrompts: false,
    canViewPrompts: false,
    canExportXlsx: false,
  },
  'AI Solutions Engineer': {
    label: 'AI Solutions Engineer',
    summary: 'Engineering access: manage datasets, run Stages 1-4, tune confidence thresholds, edit 6-block Prompts & export XLSX (no QA/reply overrides).',
    tabs: ['dashboard', 'reviews', 'analysis', 'analytics', 'validation'],
    canEditData: true,
    canRunPipeline: true,
    canReviewHuman: false,
    canApproveReplies: false,
    canEditPrompts: true,
    canViewPrompts: true,
    canExportXlsx: true,
  },
}

export function getRolePolicy(role) {
  return ROLE_POLICIES[role] || ROLE_POLICIES['Operations Lead']
}
