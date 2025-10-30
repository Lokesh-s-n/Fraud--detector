const redis = require("redis");
const { faker } = require('@faker-js/faker');

const client = redis.createClient();

client.on("error", (err) => {
  console.error("Redis error:", err);
});

client.connect().then(() => {
  console.log("✅ Connected to Redis");

  function sendFakeTransaction() {
    const transaction = {
      userId: faker.internet.userName(),
      amount: parseFloat((Math.random() * 5000 + 100).toFixed(2)),
      location: faker.address.city(),
      device: faker.commerce.productName(),
    };

    client.xAdd("transactions", "*", { data: JSON.stringify(transaction) })
      .then(() => {
        console.log("📤 Sent transaction:", transaction);
      })
      .catch(err => {
        console.error("❌ Error pushing to Redis:", err);
      });
  }

  setInterval(sendFakeTransaction, 3000);
});
