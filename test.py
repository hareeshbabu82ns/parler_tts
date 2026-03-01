import os
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer
import soundfile as sf

device = "cuda:0" if torch.cuda.is_available(
) else "mps" if torch.backends.mps.is_available() else "cpu"

model_local_path = "/Users/hareesh/dev/ai/content/models/indic-parler-tts"

# check model_local_path exists and load from there if it does
final_model_path = model_local_path if os.path.exists(
    model_local_path) else "ai4bharat/indic-parler-tts"

is_loaded_from_local = final_model_path == model_local_path


print(f"Using device: {device}\nloading model from: {final_model_path}")
model = ParlerTTSForConditionalGeneration.from_pretrained(
    final_model_path).to(device)
tokenizer = AutoTokenizer.from_pretrained(
    final_model_path)
description_tokenizer = AutoTokenizer.from_pretrained(
    model.config.text_encoder._name_or_path)

# prompt = "తపఃస్వాధ్యాయనిరతం తపస్వీ వాగ్విదాం వరమ్ | नारदं परिपप्रच्छ वाल्मीकिर्मुनिपुङ्गवम् || The ascetic Valmiki inquired Naarada, who engaged deeply in austerity and study of Vedas, best among the eloquent and eminent among sages."
# prompt = "తపఃస్వాధ్యాయనిరతం తపస్వీ వాగ్విదాం వరమ్ | నారదం పరిపప్రచ్ఛ వాల్మీకిర్మునిపుఙ్గవమ్ ||"
prompt = "The ascetic Valmiki inquired Naarada, who engaged deeply in austerity and study of Vedas, best among the eloquent and eminent among sages."
description = "A female speaker with a slightly expressive and animated speech with a slow speed and pitch. The recording is of very high quality, with the speaker's voice sounding clear and very close up."

description_input_ids = description_tokenizer(
    description, return_tensors="pt").to(device)
prompt_input_ids = tokenizer(prompt, return_tensors="pt").to(device)

generation = model.generate(input_ids=description_input_ids.input_ids,
                            attention_mask=description_input_ids.attention_mask,
                            prompt_input_ids=prompt_input_ids.input_ids,
                            prompt_attention_mask=prompt_input_ids.attention_mask)

audio_arr = generation.cpu().numpy().squeeze()
sf.write("indic_tts_out.wav", audio_arr, model.config.sampling_rate)
