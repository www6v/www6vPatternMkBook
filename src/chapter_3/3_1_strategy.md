# 3.1 策略模式

> 分类：行为型 ｜ 难度：★★☆

## 意图

定义一系列算法，把每个算法**封装成独立对象**并让它们可以互相替换。策略让算法的变化独立于使用算法的客户端。

## 解决的问题

代码里出现这样的分支，就说明算法被写死了：

```typescript
function pay(amount: number, method: "alipay" | "wechat" | "card") {
  if (method === "alipay") {
    /* ... */
  } else if (method === "wechat") {
    /* ... */
  }
}
```

每加一种支付方式都要改这个函数，且函数会不断膨胀。

## 示例代码

```typescript
interface PaymentStrategy {
  pay(amount: number): Promise<void>;
}

class AlipayStrategy implements PaymentStrategy {
  async pay(amount: number) {
    console.log(`支付宝支付 ${amount}`);
  }
}

class WechatStrategy implements PaymentStrategy {
  async pay(amount: number) {
    console.log(`微信支付 ${amount}`);
  }
}

// 客户端只依赖抽象，具体策略由外部注入
class OrderService {
  constructor(private readonly strategy: PaymentStrategy) {}

  checkout(amount: number) {
    return this.strategy.pay(amount);
  }
}

const service = new OrderService(new AlipayStrategy());
await service.checkout(100);
```

## 适用场景

- 同一行为有多个可互换的实现。
- 想把算法从类中抽离，避免庞大分支。
- 需要在运行时切换算法。

## 代价

- 类数量增加。
- 调用方需要知道有哪些策略可选（通常用配置或 DI 解决）。

## 相关模式

- **状态（State）**：策略由客户端选定且互相独立；状态由对象内部在状态迁移时自行切换。
- **命令（Command）**：策略关注「怎么做」，命令关注「做什么 + 何时执行」。
- **函数式替代方案**：很多语言里传闭包就够用了，不一定要定义一堆策略类。
