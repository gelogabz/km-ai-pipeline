# SaaS Auto Activation — Azure

**Platform:** Azure · **Category:** operations · **Level:** intermediate · **Type:** Glossary term

## Definition

A plan-level setting in Microsoft Marketplace that decouples SaaS billing from ISV fulfillment actions, introduced May 2026. When enabled, Microsoft activates the customer's subscription and begins billing immediately upon purchase completion, then sends the ISV a Subscribe webhook event as the trigger to launch onboarding — eliminating the need for the ISV to call the Activate API manually. Previously, billing depended on the ISV issuing an activation API call after the buyer completed the landing page flow. All new SaaS plans default to auto activation ON; existing plans retain the manual activation behavior unless explicitly updated.

## Used in

### Updates

- [Grow AI activation and Microsoft 365 core with new and extended Cloud Solution Provider (CSP) offers](/updates/2026-12-27-grow-ai-activation-and-microsoft-365-core-with-n/learning-path/)
