# 1.1 工厂方法模式

> 分类：创建型 ｜ 难度：★★☆

## 意图

定义一个创建对象的接口，让**子类决定实例化哪一个类**。把「创建」这一步从使用方解耦出来。

## 解决的问题

当代码里直接出现 `new ConcreteClass()`，就把实现细节写死了。一旦要替换实现、增加新实现，就得回头修改所有使用点。工厂方法把创建逻辑收拢到一个可替换的位置。

## 结构

```text
Creator (抽象创建者)
  └── create(): Product
ConcreteCreator (具体创建者)
  └── create(): Product
Product (抽象产品)
ConcreteProduct (具体产品)
```

## 示例代码

```typescript
interface Logger {
  log(message: string): void;
}

abstract class LoggerFactory {
  abstract createLogger(): Logger;
  // 模板方法：具体做什么交给子类
  log(message: string): void {
    this.createLogger().log(message);
  }
}

class ConsoleLogger implements Logger {
  log(message: string) {
    console.log(message);
  }
}

class FileLogger implements Logger {
  constructor(private readonly file: string) {}
  log(message: string) {
    require("fs").appendFileSync(this.file, message + "\n");
  }
}

class ConsoleLoggerFactory extends LoggerFactory {
  createLogger(): Logger {
    return new ConsoleLogger();
  }
}

class FileLoggerFactory extends LoggerFactory {
  constructor(private readonly file: string) {
    super();
  }
  createLogger(): Logger {
    return new FileLogger(this.file);
  }
}

// 使用方只依赖抽象，不关心具体实现
const factory = new FileLoggerFactory("/tmp/app.log");
factory.log("hello");
```

## 适用场景

- 对象的创建过程复杂，希望封装起来。
- 系统需要支持多种实现，且新增实现不希望改动已有调用方。

## 代价

- 类数量增加：每种实现都要配一个工厂类。
- 简单场景下属于过度设计，直接 `new` 更清晰。

## 与其他模式的关系

工厂方法常作为**抽象工厂**、**建造者**的基础构件；Spring 的 `BeanFactory` 是其典型变体。
