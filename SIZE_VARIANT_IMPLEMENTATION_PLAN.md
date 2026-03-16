# Size Variant Implementation Plan

## Current Issue
When vendor says "order 30 Pepsi", the bot immediately shows order summary with default crate pricing.

## Desired Flow
1. Vendor: "order 30 Pepsi"
2. Bot: "What size would you like for Pepsi? Available sizes:
   - 250ml: ₹20/bottle (24 bottles per crate = ₹480/crate)
   - 500ml: ₹35/bottle (24 bottles per crate = ₹840/crate)
   - 1L: ₹60/bottle (12 bottles per crate = ₹720/crate)
   - 2L: ₹100/bottle (12 bottles per crate = ₹1,200/crate)"
3. Vendor: "500ml"
4. Bot: Shows order summary with 30 crates of Pepsi 500ml

## Implementation Complexity

This requires:
1. ✅ New product catalog with size variants (DONE)
2. ⚠️ Session state management to track incomplete orders
3. ⚠️ Modified order parsing to detect missing size information
4. ⚠️ Interactive conversation flow (ask for size, wait for response, then continue)
5. ⚠️ Updated system prompt with size selection logic
6. ⚠️ Modified order calculation to use size-based pricing

## Challenges

### Challenge 1: Stateful Conversations
The current system is mostly stateless. We need to track:
- Which product the vendor is ordering
- What quantity they want
- Whether they've selected a size yet

### Challenge 2: Multi-turn Interactions
Current flow: Order → Summary → Address → Confirm → Payment
New flow: Order → Ask Size → Get Size → Summary → Address → Confirm → Payment

This adds complexity to the conversation management.

### Challenge 3: Backward Compatibility
Need to support both:
- Old style: "20 crates of Pepsi" (uses default pricing)
- New style: "30 Pepsi" → asks for size → calculates based on size

## Recommendation

**Option A: Full Implementation (Complex)**
- Implement complete size selection flow
- Requires significant changes to conversation logic
- Estimated time: 2-3 hours of development

**Option B: Simplified Approach (Recommended)**
- Show all sizes upfront in product catalog
- Vendor specifies size in their order: "30 Pepsi 500ml"
- Bot parses size from message
- If size not specified, ask for it
- Much simpler to implement

## Which approach would you prefer?
