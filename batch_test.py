#!/usr/bin/env python3
"""
批量模型测试脚本 — 零成本、本地运行、无需服务器

功能：
  1. 加载 YOLO 模型（只加载一次）
  2. 遍历指定目录下所有图片
  3. 直接推理（不走 HTTP API），对比 ground truth
  4. 输出准确率报告 + 误判详情

用法：
  # 测试自有标注数据（按种类目录组织）
  python3 batch_test.py --data-dir ./test-dataset --mode folder

  # 测试 YOLO 格式数据集（images/ + labels/）
  python3 batch_test.py --data-dir ./fly-training --mode yolo

  # 仅推理不对比（无标签的图片目录）
  python3 batch_test.py --data-dir ./web-images --mode predict-only

  # 同时测试 train + val
  python3 batch_test.py --data-dir ./fly-training --mode yolo --splits train,val

速度参考（MacBook Pro CPU）：
  ~30 张/秒 → 1000 张约 30 秒 → 10000 张约 5 分钟
"""

import argparse, json, os, sys, time
from collections import defaultdict
from pathlib import Path


# ─── 类别映射 ───
IDX_TO_CLASS = {
    0: 'Bactrocera cucurbitae',
    1: 'Bactrocera dorsalis',
    2: 'Bactrocera minax',
    3: 'Bactrocera scutellata',
    4: 'Bactrocera tau',
    5: 'Dacus trimacula',
}
CLASS_TO_CN = {v: k for k, v in {
    '瓜实蝇': 'Bactrocera cucurbitae',
    '橘小实蝇': 'Bactrocera dorsalis',
    '柑橘大实蝇': 'Bactrocera minax',
    '具条实蝇': 'Bactrocera scutellata',
    '南亚实蝇': 'Bactrocera tau',
    '三斑寡鬃实蝇': 'Dacus trimacula',
}.items()}


def load_model(model_path):
    """加载 YOLO 模型（整个脚本只加载一次）"""
    from ultralytics import YOLO
    print(f'加载模型: {model_path}')
    t0 = time.time()
    model = YOLO(model_path)
    print(f'加载完成 ({time.time() - t0:.1f}s)\n')
    return model


def predict_one(model, img_path):
    """对单张图片推理，返回 (predicted_class, confidence)"""
    results = model.predict(img_path, verbose=False)
    if not results or len(results) == 0:
        return '未识别到实蝇', 0.0

    r = results[0]
    if hasattr(r, 'boxes') and r.boxes is not None and len(r.boxes) > 0:
        best_idx = r.boxes.conf.argmax().item()
        conf = float(r.boxes.conf[best_idx])
        cls_id = int(r.boxes.cls[best_idx])
        return r.names.get(cls_id, f'class_{cls_id}'), conf
    return '未识别到实蝇', 0.0


def get_ground_truth_yolo(label_path):
    """从 YOLO label 文件读取 class_id"""
    if not os.path.exists(label_path):
        return None
    with open(label_path) as f:
        line = f.readline().strip()
        if line:
            return int(line.split()[0])
    return None


def get_ground_truth_folder(img_path, folder_map):
    """根据图片所在文件夹名推断种类"""
    folder = os.path.basename(os.path.dirname(img_path))
    for key, cls in folder_map.items():
        if key in folder:
            return cls
    return None


def run_test(model, image_paths, gt_func, gt_kwargs=None):
    """核心测试循环：遍历图片，推理，对比"""
    if gt_kwargs is None:
        gt_kwargs = {}

    total, correct = 0, 0
    per_class = defaultdict(lambda: {'total': 0, 'correct': 0, 'confs': []})
    errors = []
    no_detection = 0
    t0 = time.time()

    for i, img_path in enumerate(image_paths):
        expected = gt_func(img_path, **gt_kwargs)

        predicted, conf = predict_one(model, img_path)

        total += 1
        if expected:
            per_class[expected]['total'] += 1
            per_class[expected]['confs'].append(conf)

        if predicted == expected:
            correct += 1
            if expected:
                per_class[expected]['correct'] += 1
        else:
            if predicted == '未识别到实蝇':
                no_detection += 1
            errors.append({
                'file': os.path.basename(img_path),
                'expected': expected or 'N/A',
                'predicted': predicted,
                'confidence': round(conf, 4),
            })

        if (i + 1) % 500 == 0:
            acc = correct / total * 100 if total > 0 else 0
            elapsed = time.time() - t0
            print(f'  [{i+1}/{len(image_paths)}] 准确率: {acc:.1f}%  '
                  f'速度: {(i+1)/elapsed:.0f} 张/秒')

    elapsed = time.time() - t0
    return {
        'total': total, 'correct': correct, 'errors': errors,
        'no_detection': no_detection, 'elapsed': elapsed,
        'per_class': per_class,
    }


def print_report(result):
    """打印格式化的测试报告"""
    total, correct, elapsed = result['total'], result['correct'], result['elapsed']

    print('\n' + '=' * 65)
    print('                    批量测试报告')
    print('=' * 65)
    print(f'  总图片数: {total}')
    print(f'  正确数:   {correct}')
    print(f'  准确率:   {correct/total*100:.2f}%')
    print(f'  耗时:     {elapsed:.0f} 秒 ({elapsed/60:.1f} 分钟)')
    print(f'  速度:     {total/elapsed:.1f} 张/秒')
    print(f'  未检测到: {result["no_detection"]} 张')

    if result['per_class']:
        print(f'\n  {"种类":<12s} {"正确/总数":<10s} {"准确率":<7s} {"平均置信度"}' )
        print('  ' + '-' * 48)
        for cls_en in IDX_TO_CLASS.values():
            stats = result['per_class'].get(cls_en)
            if stats and stats['total'] > 0:
                t, c = stats['total'], stats['correct']
                avg_conf = sum(stats['confs']) / len(stats['confs'])
                cn = CLASS_TO_CN.get(cls_en, cls_en)
                print(f'  {cn:<10s} {c:>4d}/{t:<4d}   {c/t*100:>5.1f}%   {avg_conf:.4f}')

    if result['errors']:
        print(f'\n  误判数量: {len(result["errors"])}')
        patterns = defaultdict(int)
        for e in result['errors']:
            exp_cn = CLASS_TO_CN.get(e['expected'], e['expected'])
            pred_cn = CLASS_TO_CN.get(e['predicted'], e['predicted'])
            patterns[f"{exp_cn} → {pred_cn}"] += 1
        print('  常见误判模式:')
        for p, c in sorted(patterns.items(), key=lambda x: -x[1])[:10]:
            print(f'    {p}: {c} 次')


def main():
    parser = argparse.ArgumentParser(description='批量模型测试脚本')
    parser.add_argument('--model', default='best-fly.pt', help='模型文件路径')
    parser.add_argument('--data-dir', required=True, help='测试数据目录')
    parser.add_argument('--mode', default='yolo', choices=['yolo', 'folder', 'predict-only'],
                       help='数据组织方式: yolo(images+labels), folder(按种类分子目录), predict-only(纯推理)')
    parser.add_argument('--splits', default='train,val', help='yolo模式下要测试的子集，逗号分隔')
    parser.add_argument('--output', help='输出 JSON 报告路径（可选）')
    parser.add_argument('--max-images', type=int, default=0, help='最大测试图片数（0=不限）')
    args = parser.parse_args()

    model = load_model(args.model)

    # 收集图片路径
    image_paths = []

    if args.mode == 'yolo':
        for split in args.splits.split(','):
            split = split.strip()
            img_dir = os.path.join(args.data_dir, split, 'images')
            if os.path.isdir(img_dir):
                image_paths.extend(
                    os.path.join(img_dir, f) for f in sorted(os.listdir(img_dir))
                    if f.lower().endswith(('.jpg', '.jpeg', '.png'))
                )

        if args.max_images > 0:
            image_paths = image_paths[:args.max_images]

        # Ground truth 函数
        def gt_func(img_path):
            lbl_dir = os.path.join(os.path.dirname(os.path.dirname(img_path)), 'labels')
            name = os.path.splitext(os.path.basename(img_path))[0]
            lbl_path = os.path.join(lbl_dir, f'{name}.txt')
            gt_id = get_ground_truth_yolo(lbl_path)
            return IDX_TO_CLASS.get(gt_id) if gt_id is not None else None

    elif args.mode == 'folder':
        for root, dirs, files in os.walk(args.data_dir):
            for f in files:
                if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                    image_paths.append(os.path.join(root, f))

        if args.max_images > 0:
            image_paths = image_paths[:args.max_images]

        # 构建文件夹→类别映射
        folder_map = {}
        for cls_en, cls_cn in CLASS_TO_CN.items():
            folder_map[cls_cn] = cls_en
            folder_map[cls_en.split()[-1]] = cls_en  # 种加词

        def gt_func(img_path):
            return get_ground_truth_folder(img_path, folder_map)

    elif args.mode == 'predict-only':
        for root, dirs, files in os.walk(args.data_dir):
            for f in files:
                if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                    image_paths.append(os.path.join(root, f))

        if args.max_images > 0:
            image_paths = image_paths[:args.max_images]

        def gt_func(img_path):
            return None  # 无标签

    print(f'找到 {len(image_paths)} 张图片，开始测试...\n')

    result = run_test(model, image_paths, gt_func)
    print_report(result)

    if args.output:
        # 转成可序列化格式
        output = {
            'total': result['total'],
            'correct': result['correct'],
            'accuracy': round(result['correct']/result['total']*100, 2),
            'elapsed_seconds': round(result['elapsed'], 1),
            'speed_per_sec': round(result['total']/result['elapsed'], 1),
            'no_detection': result['no_detection'],
            'errors': result['errors'][:100],  # 最多保存100条
        }
        with open(args.output, 'w') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f'\n报告已保存: {args.output}')


if __name__ == '__main__':
    main()
