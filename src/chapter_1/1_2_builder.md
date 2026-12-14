# 1.2 建造者模式

> 分类：创建型 ｜ 难度：★★★

## 意图

将一个**复杂对象的构建过程**与它的表示分离，使同样的构建过程可以创建不同的表示。

## 解决的问题

构造函数参数过多时非常难用：

```typescript
// 参数顺序全靠记忆，调用方完全读不出每个位置是什么意思
new HttpRequest("POST", "https://api.example.com", headers, body, timeout, retries, "json");
```

建造者模式把「逐步设置属性」的过程显式化，参数变成有名字的调用。

## 示例代码

```typescript
interface HttpRequest {
  method: string;
  url: string;
  headers: Record<string, string>;
  body?: string;
  timeout: number;
}

class HttpRequestBuilder {
  private request: HttpRequest = {
    method: "GET",
    url: "",
    headers: {},
    timeout: 5000,
  };

  method(method: string) {
    this.request.method = method;
    return this;
  }

  url(url: string) {
    this.request.url = url;
    return this;
  }

  header(key: string, value: string) {
    this.request.headers[key] = value;
    return this;
  }

  body(body: string) {
    this.request.body = body;
    return this;
  }

  timeout(ms: number) {
    this.request.timeout = ms;
    return this;
  }

  build(): HttpRequest {
    return { ...this.request, headers: { ...this.request.headers } };
  }
}

// 调用处可读性显著提升
const req = new HttpRequestBuilder()
  .method("POST")
  .url("https://api.example.com/v1/users")
  .header("Content-Type", "application/json")
  .body(JSON.stringify({ name: "Ada" }))
  .timeout(10000)
  .build();
```

## 适用场景

- 参数多、且多数可选的对象（HTTP 请求、查询条件、报表配置）。
- 希望同一套构建过程产出不同表示时，可以把「构建步骤」抽成接口交给不同 Builder 实现。

## 代价

- 样板代码多，每个要建造的对象都得配一个 Builder。
- 对只有两三个简单属性的对象不划算。

## 变体：不可变 Builder

Builder 自身可以做成不可变对象（每次方法返回新实例），从而天然线程安全：

```typescript
class UrlBuilder {
  constructor(private readonly url: URL) {}
  withHash(hash: string) {
    const next = new URL(this.url);
    next.hash = hash;
    return new UrlBuilder(next);
  }
}
```
