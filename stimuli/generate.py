"""Generate stimuli with Stable Audio Open, including semantic morphs between pair endpoints.

For each pair and each alpha, the T5 text embeddings of the two prompts are interpolated:
alpha=0 is pure prompt a, alpha=1 is pure prompt b. `--interp lin` blends linearly (the norm
shrinks mid-way); `--interp slerp` blends each token spherically and keeps its norm.
The same seed is used across alphas, so the initial noise is identical and only the
semantic conditioning moves. File names carry pair, method, alpha and seed.

Requires a Hugging Face token with access to stabilityai/stable-audio-open-1.0
(accept the license on the model page, then `hf auth login`).

Examples:
    python stimuli/generate.py --alphas 0 0.25 0.5 0.75 1 --seeds 10 --out stimuli/raw
    python stimuli/generate.py --interp slerp --pairs crackle --alphas 0.25 0.5 0.75 --seeds 1
"""

import argparse
import csv
from pathlib import Path

import soundfile as sf
import torch
import yaml
from diffusers import StableAudioPipeline
from huggingface_hub import snapshot_download

DIFFUSERS_FILES = [
    "model_index.json",
    "scheduler/*",
    "tokenizer/*",
    "text_encoder/*",
    "projection_model/*",
    "transformer/*",
    "vae/*",
]


def load_pipeline(model_id, device, dtype, cpu_offload):
    path = snapshot_download(model_id, allow_patterns=DIFFUSERS_FILES)
    pipe = StableAudioPipeline.from_pretrained(path, dtype=dtype)
    if cpu_offload and device == "cuda":
        pipe.enable_model_cpu_offload()
    else:
        pipe = pipe.to(device)
    pipe.set_progress_bar_config(disable=True)
    return pipe


def encode_text(pipe, texts, device):
    tok = pipe.tokenizer(
        texts,
        padding="max_length",
        max_length=pipe.tokenizer.model_max_length,
        truncation=True,
        return_tensors="pt",
    )
    ids, mask = tok.input_ids.to(device), tok.attention_mask.to(device)
    with torch.no_grad():
        emb = pipe.text_encoder(ids, attention_mask=mask)[0]
    return emb * mask.unsqueeze(-1).to(emb.dtype), mask


def slerp_tokens(a, b, alpha, eps=1e-6):
    a32, b32 = a.float(), b.float()
    na, nb = a32.norm(dim=-1, keepdim=True), b32.norm(dim=-1, keepdim=True)
    ua, ub = a32 / na.clamp_min(eps), b32 / nb.clamp_min(eps)
    omega = torch.acos((ua * ub).sum(-1, keepdim=True).clamp(-1, 1))
    sin_omega = torch.sin(omega)
    direction = (torch.sin((1 - alpha) * omega) * ua + torch.sin(alpha * omega) * ub) / sin_omega.clamp_min(eps)
    direction = torch.where(sin_omega < eps, (1 - alpha) * ua + alpha * ub, direction)
    out = ((1 - alpha) * na + alpha * nb) * direction
    lerp = (1 - alpha) * a32 + alpha * b32
    return torch.where((na > eps) & (nb > eps), out, lerp).to(a.dtype)


def morph_embedding(emb_a, mask_a, emb_b, mask_b, alpha, method="lin"):
    if method == "slerp":
        emb = slerp_tokens(emb_a, emb_b, alpha)
    else:
        emb = (1 - alpha) * emb_a + alpha * emb_b
    return emb, torch.maximum(mask_a, mask_b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=Path(__file__).with_name("prompts.yaml"))
    ap.add_argument("--out", type=Path, default=Path("stimuli/raw"))
    ap.add_argument("--pairs", nargs="*", help="pair ids to generate (default: all)")
    ap.add_argument("--alphas", type=float, nargs="+", default=[0.0, 0.25, 0.5, 0.75, 1.0])
    ap.add_argument("--seeds", type=int, default=10, help="number of seeds per (pair, alpha)")
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--steps", type=int)
    ap.add_argument("--cpu-offload", action="store_true", help="lower VRAM use, slower")
    ap.add_argument(
        "--interp",
        choices=["lin", "slerp"],
        default="lin",
        help="lin: linear blend; slerp: per-token spherical blend that keeps embedding norms",
    )
    args = ap.parse_args()

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    gen = cfg["generation"]
    steps = args.steps or gen["steps"]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32

    pipe = load_pipeline(cfg["model"], device, dtype, args.cpu_offload)
    sr = pipe.vae.sampling_rate

    neg_emb, neg_mask = encode_text(pipe, [cfg["negative_prompt"]], device)
    pairs = [p for p in cfg["pairs"] if not args.pairs or p["id"] in args.pairs]

    args.out.mkdir(parents=True, exist_ok=True)
    meta_path = args.out / "metadata.csv"
    write_header = not meta_path.exists()
    with meta_path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if write_header:
            writer.writerow(
                ["file", "pair", "method", "alpha", "seed", "prompt_a", "prompt_b", "steps", "guidance", "model"]
            )
        for pair in pairs:
            emb_a, mask_a = encode_text(pipe, [pair["a"]["prompt"]], device)
            emb_b, mask_b = encode_text(pipe, [pair["b"]["prompt"]], device)
            for alpha in args.alphas:
                emb, mask = morph_embedding(emb_a, mask_a, emb_b, mask_b, alpha, args.interp)
                for seed in range(args.seed_offset, args.seed_offset + args.seeds):
                    name = f"{pair['id']}_{args.interp}_a{round(alpha * 100):03d}_s{seed:03d}.wav"
                    if (args.out / name).exists():
                        continue
                    audio = pipe(
                        prompt_embeds=emb,
                        attention_mask=mask,
                        negative_prompt_embeds=neg_emb,
                        negative_attention_mask=neg_mask,
                        audio_end_in_s=gen["duration_s"],
                        num_inference_steps=steps,
                        guidance_scale=gen["guidance_scale"],
                        generator=torch.Generator(device).manual_seed(seed),
                    ).audios[0]
                    sf.write(args.out / name, audio.T.float().cpu().numpy(), sr, subtype="FLOAT")
                    writer.writerow(
                        [
                            name,
                            pair["id"],
                            args.interp,
                            alpha,
                            seed,
                            pair["a"]["prompt"],
                            pair["b"]["prompt"],
                            steps,
                            gen["guidance_scale"],
                            cfg["model"],
                        ]
                    )
                    fh.flush()
                    print(name)


if __name__ == "__main__":
    main()
