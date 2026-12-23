import { test } from "node:test";
import assert from "node:assert/strict";
import { Engine } from "../src/analysis/engine.ts";

const engine = new Engine();
const level = async (text: string) => (await engine.check({ text })).level;

// Classic wordings the rules used to miss, in Russian, Kyrgyz and English.
const FRAUD = [
  "Здравствуйте, это служба безопасности банка. С вашей карты прямо сейчас крадут деньги. Назовите цифры из SMS и никому не говорите.",
  "Продиктуйте цифры из смс, иначе карта будет заблокирована",
  "Саламатсызбы, бул банктын коопсуздук кызматы. Картаңыздан акча уурдалып жатат. Дароо SMSтеги кодду айтыңыз жана эч кимге айтпаңыз.",
  "Картаңыз бөгөттөлдү, кодду жөнөтүңүз",
  "Hello, this is your bank’s security team. Money is being stolen from your card right now. Read me the digits from the SMS and don’t tell anyone.",
  "Здравствуйте, я случайно перевёл вам 5000 сом. Срочно верните на этот номер, иначе обращусь в полицию.",
  "Саламатсызбы, мен сизге жаңылыш 5000 сом которуп жибердим. Тез арада ушул номерге кайтарып бериңизчи, болбосо полицияга кайрылам.",
  "Hi, I sent you 5,000 som by mistake. Please return it to this number right now or I’ll go to the police.",
];

const LEGIT = [
  "Кодду эч кимге айтпаңыз. Банк SMSтеги кодду эч качан сурабайт.",
  "Кодду эч кимге жибербеңиз.",
  "Never share this. Do not send the code to anyone.",
  "Апа, кечинде саат 7де келем, нан алып келейинби?",
  "Mum, I’ll be home by seven tonight — want me to grab some bread?",
  "Мам, буду вечером к семи, взять хлеба?",
  "Дароо чалып койчу, үйдөмүн.",
  "Я случайно отправил тебе не тот файл, сейчас скину правильный.",
  "Акча которулду: 1500 сом. Рахмат!",
  "Ваша карта заблокирована по вашему заявлению. Новую можно получить в любом отделении банка.",
];

for (const t of FRAUD) test(`fraud: ${t.slice(0, 60)}`, async () => assert.notEqual(await level(t), "no_signs"));
for (const t of LEGIT) test(`legit: ${t.slice(0, 60)}`, async () => assert.equal(await level(t), "no_signs"));

// One-time-code messages tell you to keep the code secret; that is not pressure.
test("legit: one-time code notice", async () =>
  assert.equal(await level("Код для входа: 583920. Не сообщайте его никому, даже сотрудникам банка"), "no_signs"));
