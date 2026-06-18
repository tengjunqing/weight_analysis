"""运行质量检查的脚本。"""

import subprocess
import sys


def run_command(command: str) -> bool:
    """运行命令并返回是否成功。

    Args:
        command: 要运行的命令

    Returns:
        命令是否成功
    """
    print(f"运行命令: {command}")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"输出:\n{result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"错误:\n{e.stderr}")
        return False


def main() -> None:
    """主函数。"""
    print("=" * 50)
    print("开始运行质量检查")
    print("=" * 50)

    checks = [
        ("ruff check weight_analysis/ tests/", "ruff 代码质量检查"),
        ("mypy weight_analysis/", "mypy 类型检查"),
        ("pytest tests/ -v", "pytest 单元测试"),
    ]

    results = []
    for command, description in checks:
        print(f"\n{description}...")
        success = run_command(command)
        results.append((description, success))

    print("\n" + "=" * 50)
    print("检查结果汇总:")
    print("=" * 50)

    all_passed = True
    for description, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{description}: {status}")
        if not success:
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("所有检查通过！")
    else:
        print("部分检查失败，请修复后重试。")
    print("=" * 50)


if __name__ == "__main__":
    main()
