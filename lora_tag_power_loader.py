"""
LoRA Tag Power Loader for ComfyUI
Combines text-based LoRA tag detection with power loading and dual noise support.

Tag Format:
    <lora:name:weight>              - Model weight (CLIP uses default_weight)
    <lora:name:high:low>            - Dual noise model weights (CLIP uses default_weight)
    <lora:name:high:low:clip>       - Full control: dual noise + explicit CLIP weight

Author: Custom Node
License: MIT
"""

import re
import folder_paths
import comfy.sd
import comfy.utils
from pathlib import Path
from inspect import cleandoc


class LoraTagPowerLoader:
    """
    Power LoRA loader that detects LoRA tags in text input.
    Supports dual noise weighting for WanVideo/Hunyuan models.

    Tag Format:
    - <lora:name:weight> - Sets model weight for both high/low noise. CLIP uses default_weight.
    - <lora:name:high:low> - Different model weights for high/low noise passes. CLIP uses default_weight.
    - <lora:name:high:low:clip> - Full control: separate high/low model weights and explicit CLIP weight.

    Features:
    - Text-based tag detection (like ImpactWildcardEncode)
    - Unlimited LoRA loading (like Power Lora Loader)
    - Dual noise weight support (high/low noise passes)
    - WanVideo/Hunyuan compatibility with video_model_mode
    - LoRA caching for performance
    - Global weight multiplier for quick adjustments

    Noise Mode:
    - high_noise: Use high noise weights (for early generation passes)
    - low_noise: Use low noise weights (for detail refinement passes)
    - auto: Average of high and low weights

    For WanVideo/Hunyuan dual LoRA loading, use two instances of this node with different noise_mode settings.
    """

    def __init__(self):
        self.loaded_loras = {}  # Cache for loaded LoRA files
        self.tag_pattern = r"<lora:([^>]+)>"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {
                    "multiline": True,
                    "default": "",
                    "dynamicPrompts": False,
                    "tooltip": "Text with <lora:name:weight> tags. Single weight affects model only. Use <lora:name:high:low:clip> for full control. Tags are removed from output."
                }),
                "model": ("MODEL", {
                    "tooltip": "The model to apply LoRAs to."
                }),
                "noise_mode": ([
                    "high_noise",
                    "low_noise",
                    "auto"
                ], {
                    "default": "auto",
                    "tooltip": "Which noise weights to use: high_noise for high noise pass, low_noise for low noise pass, auto averages both. For WanVideo dual loading, use two nodes with different modes."
                }),
            },
            "optional": {
                "clip": ("CLIP", {
                    "tooltip": "CLIP to apply LoRAs to. Optional - if not provided, only model LoRAs will be applied."
                }),
                "default_weight": ("FLOAT", {
                    "default": 1.0,
                    "min": -10.0,
                    "max": 10.0,
                    "step": 0.01,
                    "tooltip": "Default weight for CLIP and for tags without weights. Model weights are set explicitly in tags."
                }),
                "weight_multiplier": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 10.0,
                    "step": 0.01,
                    "tooltip": "Global multiplier for ALL LoRA weights. 2.0 doubles all weights, 0.5 halves them. Applied after individual tag weights."
                }),
                "video_model_mode": ("BOOLEAN", {
                    "default": False,
                    "label_on": "WanVideo/Hunyuan",
                    "label_off": "Standard",
                    "tooltip": "Enable LoRA key standardization for WanVideo/Hunyuan models. Turn ON when using video models."
                }),
            }
        }

    RETURN_TYPES = ("MODEL", "CLIP", "STRING", "STRING")
    RETURN_NAMES = ("MODEL", "CLIP", "text", "lora_info")
    OUTPUT_TOOLTIPS = (
        "The model with LoRAs applied",
        "The CLIP with LoRAs applied (if CLIP input was provided)",
        "The input text with all LoRA tags removed",
        "Formatted list of loaded LoRAs with their weights and any errors"
    )
    FUNCTION = "load_loras_from_tags"
    CATEGORY = "loaders"
    DESCRIPTION = cleandoc(__doc__ or "")

    def parse_lora_tag(self, tag_content, default_weight):
        """
        Parse LoRA tag with hybrid format.

        Args:
            tag_content: String inside <lora:...>
            default_weight: Default weight used for CLIP (model weights come from tag)

        Returns:
            Dict with parsed values or None if invalid
            {
                'name': str,
                'high_noise': float (model weight for high noise),
                'low_noise': float (model weight for low noise),
                'clip': float (CLIP weight, defaults to default_weight unless explicitly set)
            }
        """
        parts = [p.strip() for p in tag_content.split(':')]

        if len(parts) < 1 or not parts[0]:
            return None

        result = {
            'name': parts[0],
            'high_noise': default_weight,
            'low_noise': default_weight,
            'clip': default_weight
        }

        try:
            if len(parts) == 2:
                # Single weight: affects model only, clip uses default
                # Format: <lora:name:0.8>
                weight = float(parts[1])
                result['high_noise'] = weight
                result['low_noise'] = weight
                result['clip'] = default_weight  # Use default, not the specified weight

            elif len(parts) == 3:
                # Dual noise: different high/low for model, clip uses default
                # Format: <lora:name:1.0:0.5>
                result['high_noise'] = float(parts[1])
                result['low_noise'] = float(parts[2])
                result['clip'] = default_weight  # Use default

            elif len(parts) >= 4:
                # Full control: high, low, clip all separate
                # Format: <lora:name:1.0:0.5:0.6>
                result['high_noise'] = float(parts[1])
                result['low_noise'] = float(parts[2])
                result['clip'] = float(parts[3])

        except (ValueError, IndexError) as e:
            print(f"[LoraTagPowerLoader] Error parsing tag '{tag_content}': {e}")
            return None

        return result

    def find_lora_file(self, name):
        """
        Find LoRA file by name with flexible matching.

        Args:
            name: LoRA name to search for

        Returns:
            Full LoRA filename or None if not found
        """
        lora_files = folder_paths.get_filename_list("loras")

        # Try exact match first (with or without extension)
        for lora_file in lora_files:
            if lora_file == name:
                return lora_file
            if Path(lora_file).stem == name:
                return lora_file

        # Try prefix match
        for lora_file in lora_files:
            file_name = Path(lora_file).name
            if file_name.startswith(name) or lora_file.startswith(name):
                return lora_file

        # Try case-insensitive match
        name_lower = name.lower()
        for lora_file in lora_files:
            if Path(lora_file).stem.lower() == name_lower:
                return lora_file

        return None

    def standardize_video_lora_keys(self, lora_data):
        """
        Standardize LoRA keys for WanVideo/Hunyuan models.
        Attempts to import WanVideoWrapper's standardization function.

        Args:
            lora_data: Dictionary of LoRA weights

        Returns:
            Standardized LoRA data dict
        """
        try:
            # Try to import WanVideoWrapper's standardization
            import sys
            import os

            # Add WanVideoWrapper to path if it exists
            wrapper_path = os.path.join(
                folder_paths.base_path,
                "custom_nodes",
                "ComfyUI-WanVideoWrapper"
            )

            if os.path.exists(wrapper_path) and wrapper_path not in sys.path:
                sys.path.insert(0, wrapper_path)

            from nodes_model_loading import standardize_lora_key_format
            return standardize_lora_key_format(lora_data)

        except ImportError:
            print("[LoraTagPowerLoader] WanVideoWrapper not found, using standard LoRA format")
            return lora_data
        except Exception as e:
            print(f"[LoraTagPowerLoader] Error standardizing keys: {e}")
            return lora_data

    def load_loras_from_tags(
        self,
        text,
        model,
        noise_mode,
        clip=None,
        default_weight=1.0,
        weight_multiplier=1.0,
        video_model_mode=False
    ):
        """
        Main function: Parse text, extract LoRA tags, apply LoRAs.

        Args:
            text: Text with embedded <lora:...> tags
            model: ComfyUI MODEL (required)
            noise_mode: Which noise weights to use (high_noise/low_noise/auto)
            clip: ComfyUI CLIP (optional)
            default_weight: Default weight if not specified in tag
            weight_multiplier: Global multiplier applied to all LoRA weights
            video_model_mode: Enable WanVideo/Hunyuan key standardization

        Returns:
            Tuple of (MODEL, CLIP, cleaned_text, lora_info_string)
        """

        # Find all LoRA tags
        matches = re.finditer(self.tag_pattern, text)
        lora_tags = [match.group(1) for match in matches]

        if not lora_tags:
            # No LoRAs found, return unchanged
            return (model, clip, text, "No LoRAs detected")

        model_lora = model
        clip_lora = clip
        lora_list = []

        print(f"\n[LoraTagPowerLoader] Found {len(lora_tags)} LoRA tag(s)")
        print(f"[LoraTagPowerLoader] Noise mode: {noise_mode}")
        print(f"[LoraTagPowerLoader] Weight multiplier: {weight_multiplier}x")
        print(f"[LoraTagPowerLoader] Video model mode: {video_model_mode}")

        for i, tag_content in enumerate(lora_tags, 1):
            # Parse tag
            lora_info = self.parse_lora_tag(tag_content, default_weight)

            if not lora_info or not lora_info['name']:
                msg = f"❌ Tag {i}: Invalid format '<lora:{tag_content}>'"
                print(f"[LoraTagPowerLoader] {msg}")
                lora_list.append(msg)
                continue

            # Find LoRA file
            lora_file = self.find_lora_file(lora_info['name'])

            if not lora_file:
                msg = f"❌ Tag {i}: '{lora_info['name']}' not found"
                print(f"[LoraTagPowerLoader] {msg}")
                lora_list.append(msg)
                continue

            # Determine which weights to use based on noise mode
            if noise_mode == "high_noise":
                model_strength = lora_info['high_noise']
                clip_strength = lora_info['clip']
                mode_label = "HIGH"
            elif noise_mode == "low_noise":
                model_strength = lora_info['low_noise']
                clip_strength = lora_info['clip']
                mode_label = "LOW"
            else:  # auto mode
                # In auto mode, we average high and low
                model_strength = (lora_info['high_noise'] + lora_info['low_noise']) / 2.0
                clip_strength = lora_info['clip']
                mode_label = "AUTO"

            # Apply global weight multiplier
            model_strength = model_strength * weight_multiplier
            clip_strength = clip_strength * weight_multiplier

            # Handle None clip like rgthree Power Lora Loader does
            if clip_lora is None:
                if clip_strength != 0:
                    print(f"[LoraTagPowerLoader] Warning: Tag {i} has clip strength but no CLIP input provided")
                clip_strength = 0

            # Load LoRA file (with caching)
            lora_path = folder_paths.get_full_path("loras", lora_file)

            if lora_path not in self.loaded_loras:
                try:
                    lora_data = comfy.utils.load_torch_file(lora_path, safe_load=True)
                    self.loaded_loras[lora_path] = lora_data
                    print(f"[LoraTagPowerLoader] Loaded LoRA file: {lora_file}")
                except Exception as e:
                    msg = f"❌ Tag {i}: Error loading '{lora_file}': {e}"
                    print(f"[LoraTagPowerLoader] {msg}")
                    lora_list.append(msg)
                    continue
            else:
                lora_data = self.loaded_loras[lora_path]

            # Handle video model LoRA key standardization
            if video_model_mode:
                lora_data = self.standardize_video_lora_keys(lora_data)

            # Apply LoRA to model and clip (skip if both strengths are zero)
            if model_strength != 0 or clip_strength != 0:
                try:
                    model_lora, clip_lora = comfy.sd.load_lora_for_models(
                        model_lora,
                        clip_lora,
                        lora_data,
                        model_strength,
                        clip_strength
                    )

                    # Format success message
                    lora_info_str = (
                        f"✓ {i}. {lora_info['name']} "
                        f"[{mode_label}] "
                        f"M:{model_strength:.2f} C:{clip_strength:.2f}"
                    )

                    if noise_mode == "auto":
                        lora_info_str += f" (H:{lora_info['high_noise']:.2f} L:{lora_info['low_noise']:.2f})"

                    lora_list.append(lora_info_str)
                    print(f"[LoraTagPowerLoader] {lora_info_str}")

                except Exception as e:
                    msg = f"❌ Tag {i}: Error applying '{lora_file}': {e}"
                    print(f"[LoraTagPowerLoader] {msg}")
                    lora_list.append(msg)
                    continue
            else:
                msg = f"⊘ Tag {i}: Skipped '{lora_info['name']}' (zero strength)"
                print(f"[LoraTagPowerLoader] {msg}")
                lora_list.append(msg)

        # Remove LoRA tags from text
        cleaned_text = re.sub(self.tag_pattern, "", text)
        # Clean up multiple spaces and trim
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()

        # Format lora list for output
        lora_list_output = "\n".join(lora_list) if lora_list else "No LoRAs loaded"

        print(f"[LoraTagPowerLoader] Processing complete\n")

        return (model_lora, clip_lora, cleaned_text, lora_list_output)


# ComfyUI Node Registration
NODE_CLASS_MAPPINGS = {
    "LoraTagPowerLoader": LoraTagPowerLoader,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LoraTagPowerLoader": "LoRA Tag Power Loader",
}
