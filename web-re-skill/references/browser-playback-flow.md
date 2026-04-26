# Browser Playback Flow

This reference is the required flow template for browser-first playback alignment.

## Phase 1: Browser Discovery

1. Start from the exact page URL the user provided, for example `https://tv.cctv.com/...shtml`.
2. Open that real page with Chrome DevTools MCP.
3. Capture a page-environment summary from the browser.
4. Identify the script bootstrap chain.
5. Identify which script creates each worker.
6. Capture the final worker source path:
   - original script path
   - blob worker source, if any
   - host-worker script, if any
7. Capture a worker-environment summary from the browser.
8. Capture network order:
   - video info request
   - playlist request
   - config request such as `H5player.json`
   - segment requests
9. Capture playback bootstrap:
   - player init call
   - `MediaSource` and `SourceBuffer` creation
   - codec strings
10. Capture main-thread to worker message order.
11. Capture worker to main-thread message order.
12. Determine the exact stage of:
   - decrypt
   - transmux
   - mux/remux
13. Save the browser flow locally.
14. Save the browser-derived environment locally.

## Phase 2: User Confirmation

Before implementing the Node recreation, present the saved flow and confirm with the user:

- Is this the correct browser playback flow?
- Is any stage missing?
- Should the local Node recreation follow this exact flow?
- Should the local Node environment be built from this exact page and worker environment?

Do not skip this confirmation step.

## Phase 3: Node Recreation

1. Reuse the real worker source or host-worker source when possible.
2. Recreate only browser fields that were observed from the target page URL.
3. Use `jsdom` only for fields that the real browser path reads.
4. Make the Node environment match the currently observed browser-derived environment.
5. Keep all message order identical to the browser.
6. Keep all fetched bytes identical to the browser inputs.
7. Do not replace the flow with an equivalent HTML player.

## Phase 4: Validation

1. Produce local output in Node.
2. Validate with bundled `ffprobe.exe`.
3. Decode-check or remux with bundled `ffmpeg.exe`.
4. Save the validation result locally.

## Red Flags

Stop and go back to the browser if any of these happen:

- a request is simulated without browser evidence
- a `location` or `navigator` field is added from memory
- a worker message is reordered or omitted
- HTML is used for the local player
- output validation is skipped
- the browser flow has not been written down and confirmed by the user
- the Node environment does not match the browser-derived environment for the input page URL
