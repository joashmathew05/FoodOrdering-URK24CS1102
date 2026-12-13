# Monolithic vs Microservices – FoodieGo

## Comparison

| Criteria | Monolithic | Microservices |
|---|---|---|
| Structure | One integrated application | Independent services |
| Deployment | Deploy the application as one unit | Services can be deployed independently |
| Scaling | Often scale the application as a whole | Scale selected services |
| Fault isolation | A failure may affect more of the application | Can isolate failures when designed well |
| Development complexity | Often simpler to start | More distributed-system complexity |
| Technology flexibility | Usually more uniform | Services can use different technologies |

## Recommendation

I would choose microservices for FoodieGo. Traffic is uneven, with menu browsing and order tracking peaking at lunch and dinner, so those services can be scaled on their own while Payments stays small. Separate services also isolate failures, so a problem in delivery tracking does not stop customers from ordering, and each service can be released independently through its own CI/CD pipeline.
