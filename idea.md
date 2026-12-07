Problem: Healthcare professionals and small business owners conduct meetings but struggle to extract structured action items, owners, and deadlines without sending sensitive data to third-party cloud services. For example, Dylan Asdale of Asdale Dynamics, LLC needs to document team meetings for ASDALE DYNAMICS, LLC while keeping all data on-premises due to privacy policies.

Who: Small business owners, team leads, and healthcare workers who must maintain privacy while capturing meeting insights. Specifically, Dylan Asdale of Asdale Dynamics, LLC (Indiana, formed Oct 2026) and similar professionals who cannot use cloud-based transcription services.

Today: They manually type notes into text files after meetings, spending 2-3x the meeting time transcribing and organizing action items. Some use Otter.ai or Fireflies.ai but must send audio/video to the cloud, violating organizational policies. Others use ChatGPT API which also sends data externally, or basic Python scripts that are ad-hoc and lack structured output.

Alternatives: 
1) Otter.ai - captures and transcribes meetings but requires sending data to cloud, has ongoing subscription costs ($8-20/month), and no local LLM integration for custom action item extraction.
2) Microsoft Teams meeting notes - functional within Microsoft ecosystem but data resides on Microsoft servers, cannot output structured JSON/Markdown for project/team organization, and lacks Ollama compatibility.

Why this wins: 
1) Local-first with Ollama - zero data leaves the user's machine, addressing privacy concerns for healthcare and corporate settings.
2) Outputs both Markdown (for human readability) and JSON (for programmatic use) formats.
3) Extracts action items with owners and deadlines using structured prompts with local Ollama models.
4) Organizes output by project/team with configurable tagging and categorization.
5) Configurable OpenAI-compatible endpoints for users who want cloud flexibility while keeping defaults local.
6) MIT licensed, no vendor lock-in, one-time setup with no recurring fees.

VERDICT: BUILD