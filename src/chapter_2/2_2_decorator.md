# 2.2 装饰器模式

> 分类：结构型 ｜ 难度：★★★

## 意图

**动态地**给对象添加额外职责，装饰器与被装饰对象拥有相同的接口，因此可以互相嵌套。

## 解决的问题

给对象加功能有两种老办法：

1. **继承**：每加一种功能就派生一个子类，类的数量爆炸。
2. **修改原类**：所有实例都背上这个功能，影响面太大。

装饰器用**组合**代替继承，功能的加变成运行时的自由选择。

## 示例代码

```typescript
interface DataSource {
  read(): string;
  write(data: string): void;
}

class FileDataSource implements DataSource {
  constructor(private readonly path: string) {}
  read() {
    return require("fs").readFileSync(this.path, "utf-8");
  }
  write(data: string) {
    require("fs").writeFileSync(this.path, data);
  }
}

// 装饰器与被装饰对象接口一致
class EncryptingDataSource implements DataSource {
  constructor(private readonly inner: DataSource) {}
  read() {
    return decrypt(this.inner.read());
  }
  write(data: string) {
    this.inner.write(encrypt(data));
  }
}

class CompressingDataSource implements DataSource {
  constructor(private readonly inner: DataSource) {}
  read() {
    return decompress(this.inner.read());
  }
  write(data: string) {
    this.inner.write(compress(data));
  }
}

// 自由叠加
const source = new CompressingDataSource(
  new EncryptingDataSource(new FileDataSource("/data.txt"))
);
source.write("hello");
```

## 适用场景

- 需要在**运行时**组合功能，或同一功能有多种可替换实现。
- 不希望修改被装饰类的原始代码。

## 代价

- 多层嵌套时对象结构不易读，调试栈会比较深。
- 每个装饰器都要转发所有接口方法，接口变动时成本高（TS 中可用 mixin 缓解）。

## TypeScript mixin 写法

用泛型约束可以把转发样板消掉：

```typescript
type Constructor<T> = new (...args: any[]) => T;

function Logged<T extends Constructor<DataSource>>(Base: T): T {
  return class extends Base {
    read() {
      console.log("read start");
      return super.read();
    }
  } as T;
}
```

## 相关模式

- **代理（Proxy）**：接口相同，但目的是控制访问而非增加功能。
- **组合（Composite）**：装饰器在结构上和组合模式高度相似，都用树形结构表达「整体与部分」。
