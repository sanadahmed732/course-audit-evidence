# The branch of Tanta

```mermaid
erDiagram
    customers {
        int customer_id PK
        text card UK
        text name
        text phone
    }
    orders {
        int order_id PK
        int customer_id FK
        date ordered_on
    }
    products {
        int product_id PK
        text name UK
        text unit
    }
```
