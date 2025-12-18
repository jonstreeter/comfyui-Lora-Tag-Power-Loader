# Z-Image LoRA Testing Guide

Complete testing and troubleshooting guide for using Z-Image LoRAs with the LoRA Tag Power Loader.

## Quick Test Checklist

### Before Testing
- [ ] Z-Image model checkpoint loaded and working in ComfyUI
- [ ] Z-Image LoRA files (.safetensors format) in `ComfyUI/models/loras/`
- [ ] LoRAs are standard format, **NOT LoKR** (LoKR format doesn't work - ComfyUI Issue #10973)
- [ ] ComfyUI server running with LoRA Tag Power Loader installed
- [ ] ShowText node available for viewing lora_info output

### Basic Functionality
- [ ] Single LoRA loads without errors
- [ ] Multiple LoRAs stack correctly
- [ ] LoRA tags removed from text output
- [ ] lora_info shows correct weights and formatting

### Weight Modes
- [ ] `high_noise` mode selects high weight values
- [ ] `low_noise` mode selects low weight values
- [ ] `auto` mode averages high and low values
- [ ] Weight calculations are mathematically correct

### Text Integration
- [ ] Cleaned text feeds to CLIPTextEncode
- [ ] No syntax errors in CLIP processing
- [ ] Generation produces expected output with LoRA effects

### Error Handling
- [ ] Missing LoRA shows clear error message
- [ ] Malformed tags caught gracefully
- [ ] No console exceptions or crashes
- [ ] Processing continues after errors

---

## Expected Console Output

### Successful Single LoRA Load

```
[LoraTagPowerLoader] Found 1 LoRA tag(s)
[LoraTagPowerLoader] Noise mode: auto
[LoraTagPowerLoader] Weight multiplier: 1.0x
[LoraTagPowerLoader] Video model mode: False
[LoraTagPowerLoader] Loaded LoRA file: zimage_style.safetensors
[LoraTagPowerLoader] ✓ 1. zimage_style [AUTO] M:0.80 C:0.80
[LoraTagPowerLoader] Processing complete
```

### Successful Multiple LoRA Load

```
[LoraTagPowerLoader] Found 3 LoRA tag(s)
[LoraTagPowerLoader] Noise mode: auto
[LoraTagPowerLoader] Weight multiplier: 1.0x
[LoraTagPowerLoader] Video model mode: False
[LoraTagPowerLoader] Loaded LoRA file: cinematic.safetensors
[LoraTagPowerLoader] ✓ 1. cinematic [AUTO] M:0.90 C:0.90
[LoraTagPowerLoader] Loaded LoRA file: detail_enhancer.safetensors
[LoraTagPowerLoader] ✓ 2. detail_enhancer [AUTO] M:0.70 C:0.70
[LoraTagPowerLoader] Loaded LoRA file: lighting.safetensors
[LoraTagPowerLoader] ✓ 3. lighting [AUTO] M:0.60 C:0.60
[LoraTagPowerLoader] Processing complete
```

### Error: LoRA Not Found

```
[LoraTagPowerLoader] Found 1 LoRA tag(s)
[LoraTagPowerLoader] Noise mode: auto
[LoraTagPowerLoader] Weight multiplier: 1.0x
[LoraTagPowerLoader] Video model mode: False
[LoraTagPowerLoader] ❌ Tag 1: 'unknown_lora' not found
[LoraTagPowerLoader] Processing complete
```

### Error: Invalid Tag Format

```
[LoraTagPowerLoader] Found 1 LoRA tag(s)
[LoraTagPowerLoader] ❌ Tag 1: Invalid format '<lora::0.8>'
[LoraTagPowerLoader] Processing complete
```

---

## Troubleshooting

### LoRA Not Found

**Symptom:**
```
❌ Tag 1: 'zimage_style' not found
```

**Common Causes:**
1. LoRA file not in `ComfyUI/models/loras/` directory
2. Filename doesn't match tag name
3. Typo in tag or filename
4. File has wrong extension (not .safetensors)

**Solutions:**
1. **Check file location:**
   ```
   Windows: dir ComfyUI\models\loras\
   Linux/Mac: ls ComfyUI/models/loras/
   ```

2. **Verify filename:** Use exact filename without extension
   - File: `my_style_v1.safetensors`
   - Tag: `<lora:my_style_v1:0.8>` ✓
   - Also works: `<lora:my_style:0.8>` (prefix match) ✓

3. **Check for typos:** Compare tag with actual filename character by character

4. **Verify file format:** Must be `.safetensors`, not `.pt`, `.pth`, or `.ckpt`

---

### Text Not Cleaned

**Symptom:**
```
Text output still contains: "A portrait <lora:zimage:0.8>"
```

**Cause:** Using original prompt input instead of node's text output

**Solution:**
1. Connect the **"text" output** (3rd output) from LoraTagPowerLoader to CLIPTextEncode
2. Do NOT use the original prompt - the node removes tags and outputs clean text
3. Verify wire connection goes from LoraTagPowerLoader → CLIPTextEncode

**Correct Workflow:**
```
LoraTagPowerLoader.text (output 3) → CLIPTextEncode.text (input)
```

---

### CLIP Not Accepting Text

**Symptom:** CLIP encoding fails or shows errors

**Common Causes:**
1. CLIP not from same Z-Image checkpoint
2. CLIP input not connected to node
3. Text has invalid characters

**Solutions:**
1. **Use matching CLIP:**
   ```
   CheckpointLoader (Z-Image) → model + clip
   Both connect to LoraTagPowerLoader inputs
   ```

2. **Verify CLIP connection:**
   - LoraTagPowerLoader has CLIP input wire
   - CLIP output connects to CLIPTextEncode

3. **Check text format:**
   - Should be clean text without tags
   - Use node's text output, not original prompt

---

### Zero Effect from LoRA

**Symptom:** LoRA loads successfully but has no visible effect on generation

**Common Causes:**
1. LoRA is LoKR format (not compatible with Z-Image)
2. Weight is too low or zero
3. LoRA not trained for Z-Image model
4. Using wrong model output from node

**Diagnostic Steps:**

**1. Check LoRA format:**
```
❌ LoKR format: NOT supported (ComfyUI Issue #10973)
✅ Standard .safetensors: Supported
```
If LoRA was trained with LoKR/Kronecker format, retrain as standard LoRA.

**2. Verify weight is non-zero:**
```
lora_info output: "✓ 1. zimage_style [AUTO] M:0.80 C:0.80"
                                            ^^^^     ^^^^
                                          Should be non-zero
```

**3. Check LoRA compatibility:**
- LoRA must be trained for Z-Image model specifically
- SDXL LoRAs won't work with Z-Image (different architecture)
- Verify LoRA source and training model

**4. Verify model connection:**
- Use node's MODEL output, not original checkpoint
- Connect: LoraTagPowerLoader.MODEL → KSampler.model

**5. Try increasing weight:**
```
Start with: <lora:name:1.0>
If no effect, try: <lora:name:1.5> or higher
```

---

### Weight Multiplier Not Working

**Symptom:** Changing weight_multiplier doesn't affect output weights

**Common Causes:**
1. Multiplier value is 1.0 (default = no change)
2. Not observing lora_info output
3. Calculation misunderstanding

**Solution:**

**1. Verify multiplier value:**
```
weight_multiplier: 2.0  (doubles all weights)
weight_multiplier: 0.5  (halves all weights)
weight_multiplier: 1.0  (no change - default)
```

**2. Check console confirms:**
```
[LoraTagPowerLoader] Weight multiplier: 2.0x  ← Should see this
```

**3. Understand calculation:**
```
Tag: <lora:style:0.8>
weight_multiplier: 2.0
Result: M:1.60 C:1.60  (0.8 × 2.0 = 1.6)
```

**4. Verify in lora_info:**
```
Original weight: 0.8
Multiplier: 2.0
Expected: 1.6
Actual from lora_info: "M:1.60 C:1.60" ✓
```

---

### Invalid Tag Format Error

**Symptom:**
```
❌ Tag 1: Invalid format '<lora:name:abc>'
```

**Common Invalid Formats:**

| Invalid Tag | Problem | Correct Format |
|-------------|---------|----------------|
| `<lora::0.8>` | Missing name | `<lora:name:0.8>` |
| `<lora:name:abc>` | Weight not a number | `<lora:name:0.8>` |
| `<lora:name>` | Missing weight | `<lora:name:0.8>` or rely on default_weight |
| `<lora name:0.8>` | Space in tag | `<lora:name:0.8>` |
| `<lora:name:0.8` | Missing closing `>` | `<lora:name:0.8>` |

**Valid Tag Formats:**
```
<lora:name:0.8>                    # Single weight
<lora:name:1.2:0.5>                # Dual noise
<lora:name:1.2:0.5:0.7>            # Full control
```

---

### CLIP Weight Warning

**Symptom:**
```
[LoraTagPowerLoader] Warning: Tag 1 has clip strength but no CLIP input provided
```

**Cause:** Tag specifies CLIP weight but CLIP input not connected

**Example:**
```
Tag: <lora:zimage:1.0:0.5:0.7>  ← Has explicit CLIP weight (0.7)
CLIP input: Not connected       ← No CLIP provided
```

**Behavior:**
- Warning logged to console
- CLIP weight automatically set to 0
- Model weight still applied normally
- Node continues processing

**Solution:**
- Connect CLIP from checkpoint to node CLIP input, OR
- Ignore warning if you only want model LoRA (not CLIP)

---

## Weight Calculation Reference

### Tag Format Examples

For a Z-Image LoRA named `"zimage_style"`:

| Tag | High | Low | Auto Mode (M) | CLIP | Notes |
|-----|------|-----|---------------|------|-------|
| `<lora:zimage_style:0.8>` | 0.8 | 0.8 | 0.8 | 0.8 | Simple single weight |
| `<lora:zimage_style:1.0:0.5>` | 1.0 | 0.5 | 0.75 | 1.0 | Dual noise (CLIP = high) |
| `<lora:zimage_style:1.0:0.5:0.6>` | 1.0 | 0.5 | 0.75 | 0.6 | Full control (explicit CLIP) |
| `<lora:zimage_style:1.2:0.3>` | 1.2 | 0.3 | 0.75 | 1.2 | Strong early, weak late |
| `<lora:zimage_style:0.3:1.1>` | 0.3 | 1.1 | 0.7 | 0.3 | Weak early, strong late |

### Noise Mode Selection

**For tag:** `<lora:zimage:1.2:0.3>`

| noise_mode | Model Weight | CLIP Weight | Label | Math |
|------------|--------------|-------------|-------|------|
| `high_noise` | 1.2 | 1.2 | [HIGH] | Uses high value |
| `low_noise` | 0.3 | 1.2 | [LOW] | Uses low value |
| `auto` | 0.75 | 1.2 | [AUTO] | (1.2 + 0.3) / 2 |

### Weight Multiplier Application

**Formula:** `final_weight = tag_weight × weight_multiplier`

**Example:**
```
Tag: <lora:style:0.8>
weight_multiplier: 2.0
Result: 0.8 × 2.0 = 1.6
Output: "✓ 1. style [AUTO] M:1.60 C:1.60"
```

**Multiple LoRAs:**
```
Tags: <lora:style:0.8> <lora:detail:0.6>
weight_multiplier: 1.5

Results:
  style:  0.8 × 1.5 = 1.2  → M:1.20
  detail: 0.6 × 1.5 = 0.9  → M:0.90
```

---

## Performance Notes

### Load Times

**First load (no cache):**
- File I/O: ~300-500ms per LoRA
- Total: ~500-800ms for single LoRA

**Cached load (same LoRA reused):**
- Memory lookup: ~5-10ms
- Total: ~10-20ms (50x faster)

**Multiple LoRAs:**
- 3 LoRAs first load: ~1.5-2 seconds
- 3 LoRAs cached: ~30-50ms

### Memory Usage

**Per LoRA file:**
- Standard LoRA (16-32 rank): ~50-100 MB
- Large LoRA (64+ rank): ~150-300 MB

**Cache overhead:**
- Minimal after first load
- LoRAs stay in memory until ComfyUI restart

**Recommendations:**
- Limit to 10-15 LoRAs per workflow for <16GB VRAM
- Restart ComfyUI if memory issues occur
- Use smaller rank LoRAs when possible

### Performance Tips

1. **Reuse LoRAs** - Same LoRA in multiple runs uses cache
2. **Batch workflows** - Process multiple prompts without restarting
3. **Limit stacking** - 3-5 LoRAs optimal, diminishing returns beyond 10
4. **Use auto mode** - Faster than switching high/low modes repeatedly

---

## Frequently Asked Questions

### Do I need video_model_mode for Z-Image?

**No.** Set `video_model_mode: OFF` for Z-Image.

Video model mode is only for WanVideo/Hunyuan models that need special LoRA key standardization. Z-Image works with standard ComfyUI LoRA loading.

---

### Can I use LoKR format LoRAs?

**No.** LoKR (Kronecker product) format LoRAs do not work with Z-Image in ComfyUI.

**Known Issue:** ComfyUI Issue #10973 - LoKR adapters fail to load correctly for Z-Image.

**Solution:** Train LoRAs using standard format in Ostris AI Toolkit (not LoKR variant).

---

### How many LoRAs can I stack?

**Technically unlimited**, but practical limits:

- **3-5 LoRAs**: Optimal - clear effects, manageable
- **10-15 LoRAs**: Maximum recommended for typical systems
- **20+ LoRAs**: Possible but diminishing returns and memory concerns

**Performance:** Each LoRA adds ~50-100ms processing time and ~100MB memory.

---

### Do LoRA weights sum or override?

**They blend/sum cumulatively.** Each LoRA modifies the model progressively:

```
Base model
  + LoRA 1 at 0.8 strength
  + LoRA 2 at 0.6 strength
  + LoRA 3 at 0.7 strength
  = Modified model with all three effects
```

**Not:** LoRA 3 overrides LoRA 2 overrides LoRA 1 ❌
**Yes:** All three LoRAs contribute to final model ✓

---

### Should I use the same weight for all LoRAs?

**No.** Fine-tune each LoRA individually based on desired effect strength.

**Example workflow:**
```
<lora:main_style:1.0> <lora:detail:0.6> <lora:lighting:0.4>
     ↑ Primary effect      ↑ Medium       ↑ Subtle
```

Use `weight_multiplier` to scale all LoRAs together for global adjustments.

---

### What's the difference between auto, high_noise, and low_noise modes?

**For Z-Image's 8-step workflow:**

- **auto**: Averages high and low weights - good for standard generation
- **high_noise**: Uses high weights - stronger LoRA effect on structure/composition (steps 1-4)
- **low_noise**: Uses low weights - stronger LoRA effect on details/refinement (steps 5-8)

**When to use:**
- **Standard images**: Use `auto` mode
- **Experimentation**: Try `high_noise` for bold structure, `low_noise` for subtle details
- **Video workflows**: May use separate high/low passes (like WanVideo), but less common for Z-Image

---

### Can I use SDXL LoRAs with Z-Image?

**No.** LoRAs are model-specific due to architecture differences:

- **SDXL**: Dual CLIP-L + CLIP-G encoders, UNet architecture
- **Z-Image**: Single Qwen 4B encoder, DiT architecture

LoRA keys won't match between architectures. You must use LoRAs trained specifically for Z-Image.

---

### How do I know if my LoRA is working?

**Check these indicators:**

1. **lora_info output shows success:**
   ```
   ✓ 1. zimage_style [AUTO] M:0.80 C:0.80
   ```

2. **Console shows file loaded:**
   ```
   [LoraTagPowerLoader] Loaded LoRA file: zimage_style.safetensors
   ```

3. **Visual comparison:**
   - Generate image WITHOUT LoRA tag
   - Generate image WITH LoRA tag
   - Compare results - should see visible difference

4. **No error messages:**
   - No "not found" errors
   - No "lora key not loaded" warnings in console

---

### Why does my LoRA have stronger effect than expected?

**Common causes:**

1. **Weight too high:**
   - Solution: Reduce from 1.0 to 0.6-0.8

2. **Multiple LoRAs stacking:**
   - Combined effect is cumulative
   - Solution: Reduce individual weights when stacking

3. **weight_multiplier set >1.0:**
   - Check if multiplier is 2.0 (doubles all weights)
   - Solution: Set to 1.0 or lower

4. **LoRA trained with high strength:**
   - Some LoRAs are "baked" stronger
   - Solution: Use weights 0.3-0.6 instead of 0.8-1.0

---

## Testing Workflow Template

### Basic Test Setup

```
1. CheckpointLoaderSimple
   - ckpt_name: "z_image.safetensors"
   Outputs: MODEL, CLIP, VAE

2. LoraTagPowerLoader
   - text: "A beautiful portrait <lora:zimage_style:0.8> with dramatic lighting"
   - model: (from CheckpointLoader)
   - clip: (from CheckpointLoader)
   - noise_mode: "auto"
   - default_weight: 1.0
   - weight_multiplier: 1.0
   - video_model_mode: False
   Outputs: MODEL, CLIP, text, lora_info

3. ShowText
   - text: (from LoraTagPowerLoader.lora_info)
   Purpose: Display LoRA loading results

4. CLIPTextEncode
   - text: (from LoraTagPowerLoader.text)  ← Use cleaned text
   - clip: (from LoraTagPowerLoader.CLIP)
   Output: CONDITIONING

5. KSampler
   - model: (from LoraTagPowerLoader.MODEL)
   - positive: (from CLIPTextEncode)
   - (rest of sampler config)
```

### Expected Results

**lora_info output:**
```
✓ 1. zimage_style [AUTO] M:0.80 C:0.80
```

**text output:**
```
A beautiful portrait with dramatic lighting
```

**Console:**
```
[LoraTagPowerLoader] Found 1 LoRA tag(s)
[LoraTagPowerLoader] Loaded LoRA file: zimage_style.safetensors
[LoraTagPowerLoader] ✓ 1. zimage_style [AUTO] M:0.80 C:0.80
[LoraTagPowerLoader] Processing complete
```

---

## Additional Resources

- **Main README**: Full documentation and examples
- **QUICK_REFERENCE.md**: Tag format cheat sheet
- **ComfyUI Issue #10973**: LoKR format compatibility issue
- **Ostris AI Toolkit**: Z-Image LoRA training (https://github.com/ostris/ai-toolkit)
- **Z-Image Model**: Official release (https://github.com/Tongyi-MAI/Z-Image)

---

## Report Issues

If you encounter problems not covered in this guide:

1. Check console output for detailed error messages
2. Verify tag format matches examples exactly
3. Confirm LoRA files are in correct directory
4. Test with a known-working LoRA first
5. Report issues with:
   - Console output (full error message)
   - Tag format used
   - LoRA file details (format, source)
   - ComfyUI and node versions
