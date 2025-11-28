# Changelog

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
