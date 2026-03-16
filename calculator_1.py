def logical_mathematics(values: list, operators: list):
    """
    直接计算赋值后的逻辑表达式
    values: 已经赋值后的变量值列表
    operators: 操作符列表，每个元素是(操作符, 左操作数索引, 右操作数索引)
    """
    # 复制values，避免修改原始数据
    result = values.copy()

    for op, left_idx, right_idx in operators:
        if op == '~':  # 非（一元操作符）
            if right_idx is not None:
                val = result[right_idx]
                result.append(not val)
            elif left_idx is not None:
                val = result[left_idx]
                result.append(not val)
        else:  # 二元操作符
            left_val = result[left_idx]
            right_val = result[right_idx]

            if op == '&':  # 与
                result.append(left_val and right_val)
            elif op == '|':  # 或
                result.append(left_val or right_val)
            elif op == '->':  # 蕴含
                result.append((not left_val) or right_val)  # 修复：添加括号
            elif op == '<->':  # 等价
                result.append(left_val == right_val)
            elif op == '^':  # 异或
                result.append(left_val != right_val)

    return result[-1] if result else None


def variable_processor(variables: list, expression: str):
    """
    处理变量的真值表生成
    variables: 变量列表
    expression: 逻辑表达式字符串
    """
    # 解析表达式
    try:
        parsed_vars, operators = operator_processor(expression)

        # 确保变量顺序一致
        if sorted(parsed_vars) != sorted(variables):
            print(f"注意: 使用解析出的变量 {parsed_vars} 而非提供的 {variables}")
            variables = parsed_vars

        # 调试：打印解析结果
        print(f"解析出的操作符序列: {operators}")

        # 过滤掉非元组形式的操作符
        valid_operators = []
        for op in operators:
            if isinstance(op, tuple) and len(op) == 3:
                valid_operators.append(op)
            elif isinstance(op, str):
                # 简单操作符，添加默认索引
                if op == '~':
                    valid_operators.append((op, None, 0))
                else:
                    valid_operators.append((op, 0, 1))

        operators = valid_operators

    except Exception as e:
        print(f"解析表达式时出错: {e}")
        import traceback
        traceback.print_exc()
        return []

    n = len(variables)
    truth_table = []

    # 生成所有可能的赋值组合
    for i in range(2 ** n):
        # 生成二进制表示
        binary_str = format(i, f'0{n}b')

        # 创建变量赋值
        values = []
        for j in range(n):
            value = binary_str[j] == '1'
            values.append(value)

        # 添加常量  # 新增：添加常量值
        values.append(True)  # 常量True
        values.append(False)  # 常量False

        # 计算表达式
        try:
            result = logical_mathematics(values, operators)
            row = values[:n] + [result]  # 修改：只保存变量值和结果（去除常量）
            truth_table.append(row)
        except Exception as e:
            print(f"计算表达式时出错: {e}")
            continue

    return truth_table


def operator_processor(expression: str):
    """
    将用户输入的字符串解析成按优先次序排列的二元式子
    返回: (variables, operators, values_indices)
    """
    # 定义操作符优先级
    precedence = {
        '~': 4,  # 非（最高优先级）
        '&': 3,  # 与
        '|': 2,  # 或
        '^': 2,  # 异或
        '->': 1,  # 蕴含
        '<->': 0  # 等价（最低优先级）
    }

    # 清理表达式
    expr = expression.replace(' ', '')

    # 提取变量
    variables = []
    for char in expr:
        if char.isalpha() and char not in variables and char not in ['T', 'F', 't', 'f']:
            variables.append(char)
    variables.sort()

    # 初始化
    operators = []
    values_stack = []  # 存储值索引的栈
    op_stack = []  # 存储操作符和位置的栈  # 修改：改为存储元组

    i = 0
    while i < len(expr):
        # 处理变量
        if expr[i].isalpha():
            if expr[i] in ['T', 't']:
                # 常量True，给它一个特殊的索引  # 新增：处理常量
                values_stack.append(len(variables))  # 在变量之后的位置
            elif expr[i] in ['F', 'f']:
                # 常量False  # 新增：处理常量
                values_stack.append(len(variables) + 1)  # 另一个特殊位置
            else:
                # 变量索引（在variables中的位置）
                var_idx = variables.index(expr[i])
                values_stack.append(var_idx)
            i += 1

        # 处理非操作符
        elif expr[i] == '~':
            # 处理连续的~  # 新增：支持连续的非操作符
            while i < len(expr) and expr[i] == '~':
                op_stack.append(('~', i))  # 修改：存储位置信息
                i += 1

        # 处理其他操作符
        elif expr[i] in '&|^':
            current_op = expr[i]
            # 处理优先级
            while (op_stack and op_stack[-1][0] != '(' and  # 修改：访问元组第一个元素
                   precedence.get(op_stack[-1][0], 0) >= precedence.get(current_op, 0)):
                op, _ = op_stack.pop()  # 修改：解包元组
                operators.append(op)

            op_stack.append((current_op, i))  # 修改：存储位置信息
            i += 1

        # 处理蕴含和等价
        elif expr[i] == '-':
            if i + 1 < len(expr) and expr[i + 1] == '>':
                current_op = '->'
                # 处理优先级
                while (op_stack and op_stack[-1][0] != '(' and
                       precedence.get(op_stack[-1][0], 0) >= precedence.get(current_op, 0)):
                    op, _ = op_stack.pop()
                    operators.append(op)

                op_stack.append((current_op, i))
                i += 2
            else:
                i += 1
        elif expr[i] == '<':
            if i + 2 < len(expr) and expr[i:i + 3] == '<->':
                current_op = '<->'
                # 处理优先级
                while (op_stack and op_stack[-1][0] != '(' and
                       precedence.get(op_stack[-1][0], 0) >= precedence.get(current_op, 0)):
                    op, _ = op_stack.pop()
                    operators.append(op)

                op_stack.append((current_op, i))
                i += 3
            else:
                i += 1

        # 处理括号
        elif expr[i] == '(':
            op_stack.append(('(', i))  # 修改：存储位置信息
            i += 1
        elif expr[i] == ')':
            while op_stack and op_stack[-1][0] != '(':  # 修改：访问元组第一个元素
                op, _ = op_stack.pop()
                operators.append(op)
            if op_stack and op_stack[-1][0] == '(':
                op_stack.pop()  # 移除 '('
            i += 1

        else:
            i += 1  # 跳过未知字符

    # 处理剩余的操作符
    while op_stack:
        op, _ = op_stack.pop()  # 修改：解包元组
        if op != '(':
            operators.append(op)

    # 为operators添加操作数索引（重构版）  # 新增：重构的索引分配逻辑
    eval_stack = []
    var_count = len(variables)

    # 添加常量
    const_true_idx = var_count
    const_false_idx = var_count + 1

    for i, op in enumerate(operators):
        if op == '~':  # 一元操作符
            if eval_stack:
                operand = eval_stack.pop()
                operators[i] = ('~', None, operand)
                # 结果的位置是当前所有值之后
                result_idx = var_count + 2 + i
                eval_stack.append(result_idx)
        else:  # 二元操作符
            if len(eval_stack) >= 2:
                right = eval_stack.pop()
                left = eval_stack.pop()
                operators[i] = (op, left, right)
                # 结果的位置是当前所有值之后
                result_idx = var_count + 2 + i
                eval_stack.append(result_idx)

    return variables, operators


def evaluate_expression(expression: str, assignment: dict):
    """
    使用赋值计算表达式的值
    """
    # 替换变量为布尔值
    expr = expression
    for var, value in assignment.items():
        expr = expr.replace(var, str(value))

    # 替换操作符为Python操作符
    expr = expr.replace('&', ' and ')
    expr = expr.replace('|', ' or ')
    expr = expr.replace('~', ' not ')
    expr = expr.replace('->', ' <= ')  # P->Q 等价于 not P or Q
    expr = expr.replace('<->', ' == ')
    expr = expr.replace('^', ' != ')

    # 计算表达式
    try:
        # 使用eval计算（注意：在生产环境中应更安全地处理）
        return eval(expr)
    except:
        # 如果eval失败，使用自定义计算
        return custom_evaluate(expr)


def custom_evaluate(expr: str):
    """
    自定义表达式求值（更安全的替代方案）
    """
    # 简化版：只处理基本的逻辑运算
    expr = expr.replace(' ', '')

    # 这里可以扩展为完整的语法分析器
    # 目前简单处理
    if '==' in expr:
        parts = expr.split('==')
        left = eval(parts[0]) if parts[0] in ['True', 'False'] else parts[0] == 'True'
        right = eval(parts[1]) if parts[1] in ['True', 'False'] else parts[1] == 'True'
        return left == right
    elif '<=' in expr:
        parts = expr.split('<=')
        left = eval(parts[0]) if parts[0] in ['True', 'False'] else parts[0] == 'True'
        right = eval(parts[1]) if parts[1] in ['True', 'False'] else parts[1] == 'True'
        return (not left) or right
    else:
        return eval(expr) if expr in ['True', 'False'] else None


def print_truth_table(variables, truth_table):
    """
    打印真值表
    """
    # 打印表头
    header = variables + ['Result']
    print(' | '.join(header))
    print('-' * (len(header) * 4 - 1))

    # 打印每一行
    for row in truth_table:
        row_str = []
        for val in row:
            row_str.append('T' if val else 'F')
        print(' | '.join(row_str))


# 示例使用
def handle_user_input(expr= None):
    """
    主函数：处理用户输入并输出真值表结果
    利用之前定义的三个核心函数
    """
    print("=" * 60)
    print("逻辑表达式真值表计算器")
    print("=" * 60)
    print("支持的操作符:")
    print("  &    : 与 (AND)")
    print("  |    : 或 (OR)")
    print("  ~    : 非 (NOT) - 可放在变量前，如 ~P")
    print("  ->   : 蕴含 (IMPLIES)")
    print("  <->  : 等价 (IFF)")
    print("  ^    : 异或 (XOR)")
    print("\n示例:")
    print("  P & Q")
    print("  P | (Q & R)")
    print("  P -> Q")
    print("  ~P & (Q | R)")
    print("  (P & Q) <-> (R | S)")
    print("\n输入 'quit', 'exit' 或 'q' 退出")
    print("=" * 60)

    while True:
        # 获取用户输入
        if expr is None:
            user_expr = input("\n请输入逻辑表达式: ").strip()
        else:
            user_expr = expr
            expr = None

        # 检查退出命令
        if user_expr.lower() in ['quit', 'exit', 'q']:
            print("\n感谢使用真值表计算器，再见！")
            break

        if not user_expr:
            print("请输入有效的逻辑表达式！")
            continue

        try:
            # 步骤1: 使用 operator_processor 处理表达式
            print(f"\n处理表达式: {user_expr}")
            print("-" * 40)

            # 解析表达式
            variables, operators = operator_processor(user_expr)

            if not variables:
                print("警告：未找到变量，表达式可能只包含常量")
                # 添加默认变量以便显示
                variables = ['P']

            print(f"解析出的变量: {variables}")
            print(f"解析出的操作序列: {operators}")

            # 步骤2: 使用 variable_processor 生成真值表
            print(f"\n生成真值表...")
            truth_table = variable_processor(variables, user_expr)

            if not truth_table:
                print("无法生成真值表，请检查表达式！")
                continue

            # 步骤3: 显示结果
            print("\n" + "=" * 60)
            print(f"表达式: {user_expr}")
            print("真值表:")
            print("-" * 60)

            # 打印表头
            header = variables + ["结果"]
            header_str = " | ".join(header)
            print(header_str)
            print("-" * len(header_str))

            # 打印每一行
            for row in truth_table:
                # 格式化显示
                row_display = []
                for val in row:
                    row_display.append("T" if val else "F")
                print(" | ".join(row_display))

            print("-" * 60)

            # 显示统计信息
            n = len(variables)
            print(f"变量数量: {n}")
            print(f"组合总数: {2 ** n}")

            # 分析表达式特性
            analyze_truth_table(truth_table, variables)

            # 显示一些示例计算
            show_example_calculations(user_expr, variables, operators)


        except Exception as e:
            print(f"\n错误: {e}")
            print("请检查表达式格式是否正确。")
            print("常见错误:")
            print("1. 操作符使用错误（如连续两个操作符）")
            print("2. 括号不匹配")
            print("3. 使用了未定义的变量名")


def analyze_truth_table(truth_table, variables):
    """
    分析真值表的特性
    """
    if not truth_table:
        return

    results = [row[-1] for row in truth_table]  # 最后一列是结果

    # 检查是否为永真式
    all_true = all(results)
    # 检查是否为永假式
    all_false = not any(results)

    print(f"\n表达式分析:")
    if all_true:
        print("  ◉ 这是一个永真式 (Tautology)")
    elif all_false:
        print("  ◉ 这是一个矛盾式 (Contradiction)")
    else:
        print("  ◉ 这是一个可满足式 (Contingency)")

    # 计算真值比例
    true_count = sum(results)
    false_count = len(results) - true_count
    true_percent = (true_count / len(results)) * 100

    print(f"  ◉ 真值比例: {true_count}真/{false_count}假 ({true_percent:.1f}%为真)")


def show_example_calculations(expression, variables, operators):
    """
    显示一些示例计算过程
    """
    print(f"\n示例计算:")
    print("-" * 40)

    # 显示所有变量为真的情况
    true_values = [True] * len(variables)
    try:
        result = logical_mathematics(true_values, operators)
        var_str = ", ".join([f"{var}=T" for var in variables])
        print(f"当 {var_str} 时:")
        print(f"  {expression} = {'T' if result else 'F'}")
    except:
        pass

    # 显示所有变量为假的情况
    false_values = [False] * len(variables)
    try:
        result = logical_mathematics(false_values, operators)
        var_str = ", ".join([f"{var}=F" for var in variables])
        print(f"当 {var_str} 时:")
        print(f"  {expression} = {'T' if result else 'F'}")
    except:
        pass

    # 显示一个交替真假的情况
    if len(variables) >= 2:
        alt_values = [True if i % 2 == 0 else False for i in range(len(variables))]
        try:
            result = logical_mathematics(alt_values, operators)
            var_str = ", ".join([f"{var}=T" if i % 2 == 0 else f"{var}=F"
                                 for i, var in enumerate(variables)])
            print(f"当 {var_str} 时:")
            print(f"  {expression} = {'T' if result else 'F'}")
        except:
            pass


# 修改 variable_processor 函数以使用 logical_mathematics

# 测试函数
def test_examples():
    """
    测试一些示例表达式
    """
    examples = [
        "P & Q",
        "P | Q",
        "P -> Q",
        "P <-> Q",
        "~P",
        "P & (Q | R)",
        "(P -> Q) & (Q -> P)",
    ]

    print("测试示例:")
    print("=" * 60)

    for expr in examples:
        print(f"\n表达式: {expr}")
        print("-" * 40)

        try:
            # 解析表达式
            variables, operators = operator_processor(expr)
            print(f"变量: {variables}")
            print(f"操作符: {operators[:5]}...")  # 只显示前5个

            # 生成真值表
            truth_table = variable_processor(variables, expr)

            if truth_table:
                print(f"真值表行数: {len(truth_table)}")
                # 显示前3行
                for i in range(min(3, len(truth_table))):
                    print(f"  行{i + 1}: {truth_table[i]}")
                if len(truth_table) > 3:
                    print(f"  ... (共{len(truth_table)}行)")
            else:
                print("无法生成真值表")

        except Exception as e:
            print(f"错误: {e}")

# 主程序入口
if __name__ == "__main__":
    import sys
    handle_user_input()