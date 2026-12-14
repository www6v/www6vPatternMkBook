# 2.3 外观模式

> 分类：结构型 ｜ 难度：★★☆

## 意图

为子系统中的**一组复杂接口**提供一个统一的高层接口，让客户端更容易使用。

## 解决的问题

调用一个子系统需要按正确顺序调用五六个对象，中途出错还要回滚。客户端被迫了解子系统的内部结构。

外观把这些调用**编排**起来，只暴露一个简单入口。

## 示例代码

```typescript
class UserService {
  constructor(private readonly db: Database, private readonly mailer: Mailer) {}

  register(name: string, email: string) {
    this.db.insert("users", { name, email });
    this.mailer.send(email, "欢迎注册");
  }
}

// 对外的唯一入口
class AppFacade {
  private readonly userService: UserService;

  constructor(private readonly db: Database, private readonly mailer: Mailer) {
    this.userService = new UserService(db, mailer);
  }

  registerUser(name: string, email: string) {
    this.userService.register(name, email);
  }

  loginUser(name: string) {
    return this.db.query("users", { name });
  }
}

// 客户端不再需要知道 UserService / Mailer / Database 的协作关系
const app = new AppFacade(db, mailer);
app.registerUser("Ada", "ada@example.com");
```

## 适用场景

- 子系统复杂、客户端只用到其中一小部分功能。
- 想降低客户端与子系统之间的耦合，为将来的重构留出余地。

## 代价

- 外观可能变成「上帝类」，塞进过多不相关职责。
- 若需要精细控制子系统的不同组合，外观反而会碍事。

## 相关模式

- **适配器**：适配器转换的是**接口形状**；外观改变的是**调用方式与粒度**。
- **中介者（Mediator）**：外观是单向的入口；中介者让多个对象通过它互相通信。

## 实践建议

不要为「可能存在的复杂性」预先造外观。等到真的出现「客户端要记住一串调用顺序」时再提炼，通常更准确。
