# Changelog

## [1.5.0] - 2025-12-16

### New Features
- **Trigger Word Extraction** - Automatically extract trigger words from LoRA metadata
  - Supports **Civitai/ModelSpec** (`modelspec.trigger_phrase`)
  - Supports **AI Toolkit/Ostris** (`trigger_word`)
  - Supports **SimpleTuner** (`trigger_word`)
  - Supports **OneTrainer** (`trigger_word`)
  - Supports **Kohya SS/FluxGym** (`ss_tag_frequency` - top 3 most frequent tags, excluding generic tags)
  - Fallback: `ss_training_comment` pattern matching
  
- **Auto-Trigger Mode** - New `auto_trigger` toggle
  - When enabled: LoRA tags are replaced with extracted trigger words at the same position
  - Solves the issue of LoRA tags appearing as artifacts in generated images
  - Example: `portrait <lora:anime_style:0.8> sunset` → `portrait anime, detailed sunset`

- **New Output: `trigger_words`** - 5th output socket
  - Returns comma-separated list of all extracted trigger words
  - Deduplicated across all loaded LoRAs
  - Useful for debugging or manual prompt construction

- **Enhanced `lora_info` Output**
  - Now shows extracted trigger words: `✓ 1. style [AUTO] M:0.80 C:0.80 | Triggers: "anime, detailed"`

### Technical Notes
- Uses `safetensors` library for efficient metadata-only reading (no full model load)
- Graceful fallback if `safetensors` not available
- Kohya tags filtered to exclude generic boilerplate (1girl, solo, white background, etc.)

## [1.4.1] - 2025-12-16

### Bug Fixes
- **Duplicate LoRA Tag Handling** - Fixed rendering issues caused by the same LoRA being applied multiple times
  - Only the first occurrence of each LoRA tag is now processed
  - Subsequent duplicates are skipped with a clear log message: `⊘ Skipped duplicate 'name' (already loaded)`
  - Case-insensitive matching (e.g., `<lora:Style:0.8>` and `<lora:style:0.6>` are treated as the same LoRA)
  - All duplicate tags are still removed from the cleaned text output

### Technical Notes
- Added `seen_loras` set to track processed LoRA names
- Deduplication happens after tag parsing but before file lookup for efficiency

## [1.4.0] - 2025-11-29

### Documentation Updates
- **Z-Image Model Support** - Added comprehensive documentation for Z-Image LoRA compatibility
  - Added Z-Image to model compatibility table in README.md
  - Created dedicated "Z-Image Support" section with usage examples and important notes
  - Added Z-Image example to QUICK_REFERENCE.md
  - Created TESTING_Z_IMAGE.md - comprehensive testing and troubleshooting guide
  - Created example workflow: examples/z_image_workflow.json

### Z-Image Compatibility
- **Verified Compatibility** - Z-Image LoRAs work with existing node implementation
  - Uses ComfyUI's universal `load_lora_for_models()` - auto-detects Z-Image architecture
  - Single Qwen 4B encoder support (simpler than SDXL's dual encoders)
  - Standard .safetensors format fully supported
  - ⚠️ **LoKR format NOT supported** (ComfyUI Issue #10973)

### Technical Notes
- No code changes required - Z-Image works through existing universal loader
- Z-Image uses single-stream DiT (S3-DiT) architecture with Qwen 4B text encoder
- Compatible with 8-step Turbo workflow using dual noise weight system
- Trained via Ostris AI Toolkit with standard LoRA format

## [1.3.0] - 2025-11-23

### Breaking Changes
- **Model Input Now Mandatory** - The `model` parameter is now required instead of optional
  - This aligns with typical LoRA loader behavior in ComfyUI
  - Workflows using this node will now require a model connection

### New Features
- **Info Panel Support** - Added `DESCRIPTION` field for ComfyUI's info panel (click the "i" icon)
  - Displays comprehensive node documentation with tag formats and features
  - Includes usage examples and noise mode explanations
- **Output Tooltips** - Added `OUTPUT_TOOLTIPS` for better clarity on what each output provides

### UI Improvements
- **Updated Model Tooltip** - Changed from "Optional - if not provided, model will pass through unchanged" to "The model to apply LoRAs to."
- **Better Documentation** - Enhanced docstring with more detailed formatting and usage information

### Technical Changes
- Function signature updated: `model` moved from optional to required parameter
- Removed unnecessary "no model input" checks since model is now guaranteed to exist
- Simplified skip logic for zero-strength LoRAs
- Added `from inspect import cleandoc` for proper docstring handling

## [1.2.0] - 2025-11-22

### New Features
- **Global Weight Multiplier** - Added `weight_multiplier` parameter to scale all LoRA weights globally
  - Set to 2.0 to double all weights, 0.5 to halve them
  - Applied after individual tag weights for easy fine-tuning
  - Useful for batch testing and quick intensity adjustments

### UI Improvements
- **Number Input for default_weight** - Changed from slider to number input for better precision
- Both `default_weight` and `weight_multiplier` use number inputs with 0.01 step precision

### Documentation
- Added Example 4 showcasing global weight multiplier usage
- Updated parameter documentation and quick reference guide

## [1.1.0] - 2025-11-22

### Updates
- **Optional Model/CLIP Inputs** - Model and CLIP are now optional, matching Power Lora Loader behavior
- **Parameter Tooltips** - Added comprehensive tooltips to all parameters for better UX
- **Improved Error Handling** - Better handling of None inputs and zero strengths
- **Documentation Updates** - Updated README and examples to reflect optional inputs
- **Compatibility Confirmation** - Documented full support for Flux, SDXL, Wan, Qwen, HunyuanVideo, and SD models

### Technical Changes
- Changed function signature: `text` and `noise_mode` are required, `model` and `clip` are optional
- Added warning when clip strength is specified but no CLIP input provided
- Skip LoRA application when model is None or all strengths are zero
- Maintains compatibility with standard ComfyUI weighting method (same as Power Lora Loader)

### Confirmed Model Support
- ✅ Flux (Black Forest Labs) - CLIP-L + T5-XXL
- ✅ SDXL - CLIP-L + CLIP-G dual encoders
- ✅ Wan/WanVideo 2.1/2.2 - UMT5-XXL (with video_model_mode)
- ✅ Qwen2-VL - Qwen25-7B-VLI vision-language model
- ✅ HunyuanVideo - Llama + T5 (with video_model_mode)
- ✅ SD 1.5/2.1 - Standard CLIP-L

## [1.0.0] - 2025-11-22

### Initial Release

#### Features
- **Text-Based LoRA Loading** - Parse `<lora:...>` tags from text input
- **Dual Noise Weighting** - Support for different weights at high/low noise levels
- **Three Tag Formats**:
  - Single weight: `<lora:name:0.8>`
  - Dual noise: `<lora:name:1.2:0.4>`
  - Full control: `<lora:name:1.2:0.4:0.6>`
- **Video Model Support** - WanVideo/Hunyuan LoRA key standardization
- **Flexible Name Matching** - Smart LoRA file discovery
- **LoRA Caching** - Performance optimization for repeated loads
- **Clean Text Output** - Tags removed for CLIP encoding
- **Debug Output** - lora_info string showing loaded LoRAs

#### Node Parameters
- `model` (required) - Model input
- `clip` (required) - CLIP input
- `text` (required) - Text with embedded LoRA tags
- `noise_mode` (required) - high_noise / low_noise / auto
- `default_weight` (optional) - Default weight (1.0)
- `video_model_mode` (optional) - Enable video model key standardization

#### Outputs
- `MODEL` - Model with LoRAs applied
- `CLIP` - CLIP with LoRAs applied
- `text` - Cleaned text (tags removed)
- `lora_info` - Debug information string

#### Documentation
- Comprehensive README with examples
- Quick reference guide
- Example workflow
- Parser test suite

### Technical Details
- Regex pattern: `r"<lora:([^>]+)>"`
- Progressive complexity parsing (1/2/3 parameter formats)
- Clip strength follows high_noise in dual mode
- Auto mode averages high and low weights
- WanVideoWrapper integration for video models

### Known Limitations
- Requires manual node refresh if WanVideoWrapper installed after this node
- Auto mode uses simple average (no weighted blending options yet)
- No built-in wildcard expansion (use with ImpactWildcardEncode for that)
- No visual UI for LoRA management (text-only interface)

### Future Possibilities
- LoRA Block Weight (LBW) support
- Wildcard integration
- Visual LoRA browser widget
- Batch prompt processing
- LoRA metadata display
- Trigger word extraction
- Preset management
