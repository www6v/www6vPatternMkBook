# 1.3 单例模式

> 分类：创建型 ｜ 难度：★★☆

## 意图

保证一个类**只有一个实例**，并提供一个全局访问点。

## 解决的问题

有些资源天生全局唯一：配置中心、连接池、缓存、ID 生成器。随意创建多个实例会导致状态不一致或资源浪费。

## 实现方式

### 1. 饿汉式（Eager Singleton）

```typescript
class Config {
  private static readonly instance = new Config();

  private constructor(private readonly values: Record<string, string> = {}) {}

  static getInstance(): Config {
    return Config.instance;
  }

  get(key: string) {
    return this.values[key];
  }
}
```

类加载时就创建好，线程安全，代价是启动时立即占用资源。

### 2. 懒汉式 + 双重检查（Lazy + Double-Checked Locking）

```typescript
class Config {
  private static instance: Config | null = null;

  private constructor() {}

  static getInstance(): Config {
    if (Config.instance === null) {
      // 这里的检查必须在加锁之后、实例化之前
      if (Config.instance === null) {
        Config.instance = new Config();
      }
    }
    return Config.instance;
  }
}
```

加锁只保护首次创建，后续访问走无锁快路径。

### 3. 模块单例（TypeScript 惯用写法）

```typescript
// config.ts
export const config = loadConfig();
```

ES 模块本身是惰性求值且只执行一次，天然就是单例，无需额外样板代码。

## 适用场景

- 全局配置、全局缓存、线程池、连接池。
- 需要协调跨模块的共享状态时。

## 代价与注意事项

- **全局可访问性是双刃剑**：单例把「谁在修改状态」变得难以追踪，也使单元测试难以隔离。
- **隐式依赖**：调用方从构造函数依赖变成对全局对象的依赖。
- **序列化与多进程**：进程内唯一不等于跨进程唯一。
- 一般建议：优先用**依赖注入**传递实例，而不是直接引用全局单例。

## 相关模式

- **享元（Flyweight）**：共享的是可复用对象的一部分状态，而非整个对象。
- **门面（Facade）**：常用于隐藏一串复杂单例的协作。
