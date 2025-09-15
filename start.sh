#!/bin/bash

# HR管理系统快速启动脚本

echo "=================================="
echo "HR管理系统快速启动脚本"
echo "=================================="

# 检查Python版本
python_cmd=""
if command -v python3 &> /dev/null; then
    python_cmd="python3"
elif command -v python &> /dev/null; then
    python_cmd="python"
else
    echo "错误: 未找到Python解释器"
    exit 1
fi

echo "使用Python命令: $python_cmd"

# 检查pip
pip_cmd=""
if command -v pip3 &> /dev/null; then
    pip_cmd="pip3"
elif command -v pip &> /dev/null; then
    pip_cmd="pip"
else
    echo "错误: 未找到pip"
    exit 1
fi

echo "使用pip命令: $pip_cmd"

echo ""
echo "1. 安装依赖包..."
$pip_cmd install Django==4.2.7 openpyxl Pillow python-dateutil

echo ""
echo "2. 生成数据库迁移文件..."
$python_cmd manage.py makemigrations departments employees attendance salary recruitment

echo ""
echo "3. 执行数据库迁移..."
$python_cmd manage.py migrate

echo ""
echo "4. 创建测试数据..."
$python_cmd init_data.py

echo ""
echo "5. 启动开发服务器..."
echo "服务器启动后，请访问: http://127.0.0.1:8000/"
echo "管理后台地址: http://127.0.0.1:8000/admin/"
echo ""
echo "登录信息:"
echo "- 管理员: admin / admin123"
echo "- 员工示例: zhang_ceo / 123456"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

$python_cmd manage.py runserver