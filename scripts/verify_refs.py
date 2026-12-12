#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 Crossref bibliographic 查询核实候选文献的元数据与 DOI。
限流：列表查询 1 req/s。输出 verify_results.json 供人工复核。"""
import json, time, sys, difflib, urllib.parse
import requests

MAILTO = "survey-local@localhost"

CANDIDATES = [
    # key, title query
    ("unet", "U-Net: Convolutional Networks for Biomedical Image Segmentation"),
    ("unet3d", "3D U-Net: Learning Dense Volumetric Segmentation from Sparse Annotation"),
    ("vnet", "V-Net: Fully Convolutional Neural Networks for Volumetric Medical Image Segmentation"),
    ("deepmedic", "Efficient multi-scale 3D CNN with fully connected CRF for accurate brain lesion segmentation"),
    ("resnet", "Deep Residual Learning for Image Recognition"),
    ("densenet", "Densely Connected Convolutional Networks"),
    ("fcn", "Fully Convolutional Networks for Semantic Segmentation"),
    ("alexnet", "ImageNet Classification with Deep Convolutional Neural Networks"),
    ("vgg", "Very Deep Convolutional Networks for Large-Scale Image Recognition"),
    ("attention_unet", "Attention U-Net: Learning Where to Look for the Pancreas"),
    ("deeplabv3p", "Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation"),
    ("nnunet", "nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation"),
    ("mednext", "MedNeXt: Transformer-driven Scaling of ConvNets for Medical Image Segmentation"),
    ("transformer_attn", "Attention Is All You Need"),
    ("vit", "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale"),
    ("swin", "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows"),
    ("unetr", "UNETR: Transformers for 3D Medical Image Segmentation"),
    ("swinunetr", "Swin UNETR: Swin Transformers for Semantic Segmentation of Brain Tumors in MRI Images"),
    ("transbts", "TransBTS: Multimodal Brain Tumor Segmentation Using Transformer"),
    ("nnformer", "nnFormer: Interleaved Transformer for Volumetric Segmentation"),
    ("cotr", "CoTr: Efficiently Bridging CNN and Transformer for 3D Medical Image Segmentation"),
    ("unetrpp", "UNETR++: Delving into Efficient and Accurate 3D Medical Image Segmentation"),
    ("swin_pretrain", "Self-Supervised Pre-Training of Swin Transformers for 3D Medical Image Analysis"),
    ("mamba", "Mamba: Linear-Time Sequence Modeling with Selective State Spaces"),
    ("umamba", "U-Mamba: Enhancing Long-range Dependency for Biomedical Image Segmentation"),
    ("segmamba", "SegMamba: Long-range Sequential Modeling Mamba for 3D Medical Image Segmentation"),
    ("mambaunet", "Mamba-UNet: UNet-Like Pure Visual Mamba for Medical Image Segmentation"),
    ("mae", "Masked Autoencoders Are Scalable Vision Learners"),
    ("sam", "Segment Anything"),
    ("medsam", "Segment anything in medical images"),
    ("sammed3d", "SAM-Med3D"),
    ("models_genesis", "Models Genesis: Generic Autodidactic Models for 3D Medical Image Analysis"),
    ("medicalnet", "Med3D: Transfer Learning for 3D Medical Image Analysis"),
    ("brats_menze", "The Multimodal Brain Tumor Image Segmentation Benchmark (BRATS)"),
    ("brats_scidata", "Advancing The Cancer Genome Atlas glioma MRI collections with expert segmentation labels and radiomic features"),
    ("brats_bakas", "Identifying the Best Machine Learning Algorithms for Brain Tumor Segmentation, Progression Assessment, and Overall Survival Prediction in the BRATS Challenge"),
    ("brats2021_baid", "The RSNA-ASNR-MICCAI BraTS 2021 Benchmark on Brain Tumor Segmentation and Radiogenomic Classification"),
    ("msd", "A large annotated medical image dataset for the development and evaluation of segmentation algorithms"),
    ("fets", "Federated learning enables big data for rare cancer boundary detection"),
    ("isles2015", "ISLES 2015 - A public evaluation benchmark for ischemic stroke lesion segmentation from multispectral MRI"),
    ("monai", "MONAI: An open-source framework for deep learning in healthcare"),
    ("dice1945", "Measures of the Amount of Ecologic Association Between Species"),
    ("taha_metrics", "Metrics for evaluating 3D medical image segmentation: analysis, selection, and tool"),
    ("metrics_reloaded", "Metrics reloaded: recommendations for image analysis validation"),
    ("azad2025", "Addressing missing modality challenges in MRI images: A comprehensive review"),
    ("who_cns5", "The 2021 WHO Classification of Tumors of the Central Nervous System: a summary"),
    ("cbtrus", "CBTRUS Statistical Report Primary Brain and Other Central Nervous System Tumors Diagnosed in the United States"),
    ("hemis", "Hetero-Modal Image Segmentation"),
    ("smunet", "SMU-Net: Style matching U-Net for brain tumor segmentation with missing modalities"),
    ("mmcformer", "MMC-Former: Missing Modality Compensation Transformer for Brain Tumor Segmentation"),
    ("m3ae", "M3AE: Multimodal representation learning for brain tumor segmentation with missing modalities"),
    ("robust_ms", "Robust multimodal brain tumor segmentation via feature disentanglement and gated fusion"),
]


def norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def query_crossref(title):
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode({
        "query.bibliographic": title, "rows": 3, "mailto": MAILTO,
    })
    r = requests.get(url, timeout=30, headers={"User-Agent": f"local-survey-verify (mailto:{MAILTO})"})
    r.raise_for_status()
    return r.json()["message"]["items"]


def main():
    results = {}
    for i, (key, title) in enumerate(CANDIDATES):
        try:
            items = query_crossref(title)
        except Exception as e:
            results[key] = {"query": title, "status": f"error: {e}"}
            print(f"[{i+1}/{len(CANDIDATES)}] {key}: ERROR {e}", flush=True)
            time.sleep(2)
            continue
        best = None
        for it in items:
            t = (it.get("title") or [""])[0]
            sim = difflib.SequenceMatcher(None, norm(title), norm(t)).ratio()
            if best is None or sim > best[0]:
                best = (sim, it)
        if best and best[0] >= 0.80:
            it = best[1]
            authors = [f"{a.get('family','')} {a.get('given','')}".strip() for a in it.get("author", [])][:8]
            yr = None
            for f in ("published", "issued", "published-print", "published-online"):
                if f in it and it[f].get("date-parts", [[None]])[0][0]:
                    yr = it[f]["date-parts"][0][0]
                    break
            results[key] = {
                "query": title, "status": "ok", "similarity": round(best[0], 3),
                "title": (it.get("title") or [""])[0],
                "doi": it.get("DOI"),
                "year": yr,
                "container": (it.get("container-title") or [""])[0],
                "type": it.get("type"),
                "authors": authors,
                "cited_by": it.get("is-referenced-by-count"),
            }
            print(f"[{i+1}/{len(CANDIDATES)}] {key}: OK sim={best[0]:.2f} doi={it.get('DOI')}", flush=True)
        else:
            results[key] = {"query": title, "status": "no_match",
                            "best_sim": round(best[0], 3) if best else 0,
                            "best_title": (best[1].get("title") or [""])[0] if best else None}
            print(f"[{i+1}/{len(CANDIDATES)}] {key}: NO MATCH (best sim {best[0]:.2f})" if best else f"[{i+1}/{len(CANDIDATES)}] {key}: NO RESULTS", flush=True)
        time.sleep(1.1)
    out = sys.argv[1] if len(sys.argv) > 1 else "verify_results.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    ok = sum(1 for v in results.values() if v["status"] == "ok")
    print(f"\nDone: {ok}/{len(CANDIDATES)} verified -> {out}")


if __name__ == "__main__":
    main()
