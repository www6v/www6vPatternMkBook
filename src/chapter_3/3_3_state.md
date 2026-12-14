# 3.3 状态模式

> 分类：行为型 ｜ 难度：★★★

## 意图

允许一个对象在**内部状态改变时改变它的行为**，看起来就像修改了自己的类。

## 解决的问题

用布尔标志表示状态，条件分支会不断膨胀：

```typescript
class Order {
  private isPaid = false;
  private isShipped = false;
  private isRefunded = false;

  pay() {
    if (this.isPaid) throw new Error("已支付");
    if (this.isShipped) throw new Error("已发货，不可支付");
    if (this.isRefunded) throw new Error("已退款");
    this.isPaid = true;
  }
}
```

每个方法都要重复检查一串标志，新加一个状态就要改所有方法。

## 示例代码

```typescript
interface OrderState {
  pay(): void;
  ship(): void;
  refund(): void;
  readonly name: string;
}

class PaidState implements OrderState {
  readonly name = "已支付";
  constructor(private readonly order: Order) {}

  pay() {
    throw new Error("订单已支付");
  }
  ship() {
    this.order.setState(new ShippedState(this.order));
  }
  refund() {
    this.order.setState(new RefundedState(this.order));
  }
}

class ShippedState implements OrderState {
  readonly name = "已发货";
  constructor(private readonly order: Order) {}

  pay() {
    throw new Error("已发货的订单不能支付");
  }
  ship() {
    throw new Error("订单已发货");
  }
  refund() {
    this.order.setState(new RefundedState(this.order));
  }
}

class Order {
  private state: OrderState;

  constructor() {
    this.state = new PendingState(this);
  }

  setState(state: OrderState) {
    this.state = state;
  }

  pay() {
    this.state.pay();
  }
  ship() {
    this.state.ship();
  }
  refund() {
    this.state.refund();
  }
  get status() {
    return this.state.name;
  }
}
```

现在每个状态自己知道「在当前状态下哪些操作合法」，新增状态只需实现 `OrderState` 接口，不用改已有状态类。

## 适用场景

- 对象行为随状态变化明显，条件分支开始难以维护。
- 状态流转规则复杂（如工作流、订单、审批流）。

## 代价

- 类数量增加，每个状态一个类。
- 状态之间的流转关系分散在各状态类中，整体流程需要在多处拼读才能看清。

## 替代方案：状态机表

状态较少时，用一张表驱动通常更紧凑：

```typescript
const TRANSITIONS: Record<string, Partial<Record<"pay" | "ship" | "refund", string>>> = {
  pending: { pay: "paid", ship: "shipped" },
  paid: { ship: "shipped", refund: "refunded" },
  shipped: { refund: "refunded" },
  refunded: {},
};
```

## 相关模式

- **策略（Strategy）**：策略由客户端挑选；状态由对象自己迁移。
- **命令（Command）**：命令把「触发一次操作」表达为可传递、可存储的对象。
