# 2.1 适配器模式

> 分类：结构型 ｜ 难度：★★☆

## 意图

把一个类的接口**转换成客户端期望的另一个接口**，让原本因接口不兼容而无法协作的类可以一起工作。

## 解决的问题

你接入了一个第三方支付库，它的接口是 `charge(amount: number)`，而你的业务代码期望 `pay(order: Order)`。适配器在中间做一次接口翻译。

## 三种形态

### 1. 类适配器（继承 / 实现）

```typescript
interface PaymentGateway {
  pay(order: Order): Promise<void>;
}

class LegacyGateway {
  charge(amount: number): Promise<string> {
    return Promise.resolve(`tx_${amount}`);
  }
}

class LegacyGatewayAdapter implements PaymentGateway {
  constructor(private readonly legacy: LegacyGateway) {}

  async pay(order: Order): Promise<void> {
    const txId = await this.legacy.charge(order.amount);
    console.log(`已支付 ${txId}`);
  }
}
```

### 2. 对象适配器（组合，更常用）

```typescript
class LegacyGatewayAdapter implements PaymentGateway {
  constructor(private readonly legacy: LegacyGateway) {}
  async pay(order: Order): Promise<void> {
    await this.legacy.charge(order.amount);
  }
}
```

### 3. 适配器工厂（把适配逻辑集中到一处）

```typescript
function createGateway(kind: "new" | "legacy"): PaymentGateway {
  return kind === "new" ? new NewGateway() : new LegacyGatewayAdapter(new LegacyGateway());
}
```

## 适用场景

- 集成第三方库、遗留系统或不同协议的接口。
- 单元测试中把真实依赖替换成简易适配器。

## 代价

- 多一层间接，理解成本略增。
- 适配器若不断「打补丁」，说明两边接口差异太大，可能需要先重构被适配方。

## 相关模式

- **外观（Facade）**：同样是接口转换，但外观简化的是「一批对象的使用」，适配器转换的是「单个对象的接口」。
- **装饰器（Decorator）**：接口不变、包装组合；适配器是接口改变、包装实现。
