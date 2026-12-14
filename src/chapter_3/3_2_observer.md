# 3.2 观察者模式

> 分类：行为型 ｜ 难度：★★★

## 意图

定义对象间的**一对多**依赖：当一个对象（主题）状态改变时，所有依赖它的对象（观察者）都会自动收到通知并更新。

## 解决的问题

一个事件发生后，关心它的模块可能有五六个。若由事件方挨个去调用，会造成双向耦合：加一个监听方就要改事件方。

## 示例代码

```typescript
type Listener<T> = (payload: T) => void;

class EventEmitter<T> {
  private listeners: Listener<T>[] = [];

  subscribe(listener: Listener<T>): () => void {
    this.listeners.push(listener);
    // 返回取消订阅函数
    return () => {
      this.listeners = this.listeners.filter((l) => l !== listener);
    };
  }

  emit(payload: T): void {
    // 复制一份，避免回调中订阅导致遍历异常
    for (const listener of [...this.listeners]) {
      listener(payload);
    }
  }
}

// 使用
const emitter = new EventEmitter<{ id: number }>();
const unsubscribe = emitter.subscribe(({ id }) => console.log(`收到 ${id}`));

emitter.emit({ id: 1 });
unsubscribe();
emitter.emit({ id: 2 }); // 不再有输出
```

## 适用场景

- 发布/订阅：UI 组件响应数据变化、事件总线、响应式框架。
- 一个变化需要触发多个互不相关的后续动作。

## 代价与陷阱

- **链式反应**：一个观察者触发另一个事件，容易造成难以追踪的级联。
- **顺序敏感**：观察者执行顺序可能影响结果，尽量保证观察者之间无依赖。
- **内存泄漏**：忘记取消订阅会一直持有引用，回调里捕获大对象时尤其明显。
- **事件风暴**：在高频场景下，考虑节流、批处理或改用更明确的依赖注入。

## 进阶：中间件管道

很多现代框架把观察者模式扩展成「中间件链」，每个中间件既能处理事件，也能决定是否继续传递：

```typescript
type Middleware<T> = (payload: T, next: (p: T) => void) => void;

function createPipeline<T>(middlewares: Middleware<T>[]) {
  return (initial: T) => {
    const dispatch = (i: number, payload: T) => {
      if (i >= middlewares.length) return;
      middlewares[i](payload, (p) => dispatch(i + 1, p));
    };
    dispatch(0, initial);
  };
}
```

Express、Koa 的中间件机制就是这一模式的延伸。
