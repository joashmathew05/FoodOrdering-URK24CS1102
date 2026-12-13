# API Gateway and Microservices Best Practices – FoodieGo

## What does an API Gateway do?

- Provides one entry point for clients.
- Routes requests to the appropriate service.
- Can support authentication and rate limiting.

**Example:** A Place Order request is routed to the Order Service.

### Routing in FoodieGo

| Client request | Routed to |
|---|---|
| Browse restaurants and menus | Menu Service |
| Place an order | Order Service |
| Make a payment | Payment Service |
| Track a delivery | Delivery Service |

## Five microservices best practices

1. **Single responsibility:** Each service does one job. For example, the Payment Service handles only payments.
2. **Loose coupling:** Services talk to each other through APIs and do not share internal code or tables, so a change in one does not break the others.
3. **Independent deployment:** Each service can be released on its own. The Menu Service can be updated without redeploying Cart or Payments.
4. **Fault isolation:** A failure stays inside one service. If delivery tracking goes down, customers can still browse and order.
5. **Independent scaling:** Busy services are scaled on their own. Menu and Cart can be scaled at dinner time without scaling Payments.
