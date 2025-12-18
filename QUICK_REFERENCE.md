# LoRA Tag Power Loader - Quick Reference

## Tag Format Cheat Sheet

```
<lora:name:weight>              → Same weight everywhere
<lora:name:high:low>            → Dual noise (common for video)
<lora:name:high:low:clip>       → Full control
```

## Quick Examples

### Image Generation
```
A portrait <lora:realistic:0.8> in natural lighting
```

### Video (WanVideo/Hunyuan) - High Noise Pass
```
Text: Epic battle <lora:cinematic:1.5:0.3> <lora:motion:1.0:0.4>
Noise Mode: high_noise
Video Model Mode: ON
```

### Video (WanVideo/Hunyuan) - Low Noise Pass
```
Text: Epic battle <lora:cinematic:1.5:0.3> <lora:motion:1.0:0.4>
Noise Mode: low_noise
Video Model Mode: ON
```

### Z-Image (Single Qwen Encoder)
```
Text: A beautiful portrait <lora:zimage_style:0.8> with dramatic lighting
Noise Mode: auto
Video Model Mode: OFF

Output:
✓ 1. zimage_style [AUTO] M:0.80 C:0.80
Text: "A beautiful portrait with dramatic lighting"
```

**Notes:**
- Use standard .safetensors LoRAs (LoKR format not supported)
- No special configuration needed - works automatically
- Single encoder simpler than SDXL dual encoders

## Parameters Quick Guide

| Parameter | Values | Default | Notes |
|-----------|--------|---------|-------|
| noise_mode | high_noise / low_noise / auto | auto | Which weights to apply |
| default_weight | -10.0 to 10.0 | 1.0 | Used when tag has no weight |
| weight_multiplier | 0.0 to 10.0 | 1.0 | Global multiplier for ALL weights |
| video_model_mode | ON / OFF | OFF | Enable for WanVideo/Hunyuan |

## Common Patterns

### Multiple LoRAs
```
<lora:style:0.8> <lora:lighting:0.6> <lora:detail:1.2>
```

### Strong at High Noise, Weak at Low
```
<lora:structure:1.5:0.3>
```
Use for: Overall composition, style, motion

### Weak at High Noise, Strong at Low
```
<lora:details:0.4:1.2>
```
Use for: Fine details, textures, sharpness

### Balanced Dual Noise
```
<lora:color_grade:0.7:0.7>
```
Use for: Effects that should stay consistent

## Outputs

1. **MODEL** - Model with LoRAs applied
2. **CLIP** - CLIP with LoRAs applied
3. **text** - Original text with tags removed
4. **lora_info** - Debug info showing what was loaded

## Tips

- **Connect text output to CLIP encoder** for clean prompts
- **Use lora_info output** to verify LoRAs loaded correctly
- **Start with auto mode** before fine-tuning with high/low
- **Enable video_model_mode** only for WanVideo/Hunyuan
- **LoRA names are flexible** - partial matches work

## Typical Workflow

```
CheckpointLoader → LoraTagPowerLoader → CLIPTextEncode → KSampler
                          ↓
                    lora_info → ShowText (for debugging)
```

## Model Compatibility

**Fully supported models:**
- ✅ Flux (CLIP-L + T5-XXL)
- ✅ SDXL (CLIP-L + CLIP-G)
- ✅ Wan/WanVideo (UMT5-XXL) - Enable video_model_mode
- ✅ Qwen2-VL (Qwen25-7B)
- ✅ HunyuanVideo (Llama + T5) - Enable video_model_mode
- ✅ Z-Image (Qwen 4B) - Standard .safetensors only, LoKR not supported
- ✅ SD 1.5/2.1 (CLIP-L)

All models use standard ComfyUI weighting method.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| LoRA not found | Check filename, use exact name from loras folder |
| Wrong weights | Verify tag format matches examples |
| Video LoRAs fail | Enable video_model_mode, install WanVideoWrapper |
| Tags still in output | Check you're using the "text" output, not original input |
