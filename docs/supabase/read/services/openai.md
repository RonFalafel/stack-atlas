# OpenAI

The assistant in the dashboard. Works only when you set OPENAI_API_KEY.

- Where: Outside
- Proof: supabase/docker/docker-compose.yml:52@e62ad28740

## Gets

- `language model call (Vercel AI SDK)` (http) from [studio](studio.md), partial. Only when OPENAI_API_KEY is set.
  - Proof: `supabase/apps/studio/lib/ai/model.ts:66@e62ad28740`, `supabase/apps/studio/routes/api/ai/sql/generate-v4.ts:135@e62ad28740`
