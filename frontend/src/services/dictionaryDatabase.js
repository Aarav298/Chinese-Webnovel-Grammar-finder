import {openDB} from "idb";

const DATABASE_NAME = "ChineseAppDB";
const DATABASE_VERSION = 1;

const openDictionaryDB = () => {
    return openDB(DATABASE_NAME, DATABASE_VERSION, {
        upgrade(db) {
            if (!db.objectStoreNames.contains("dictionary")) {
                db.createObjectStore("dictionary", {
                    keyPath: "simplified"
                })
            }

            if (!db.objectStoreNames.contains("metadata")) {
                db.createObjectStore("metadata", {
                    keyPath: "key"
                })
            }
        }
    })
}

export const importDictionary = async (dataset) => {
    const db = await openDictionaryDB();

    const transaction = db.transaction(["dictionary", "metadata"], "readwrite");

    const dictionaryStore = transaction.objectStore("dictionary");
    const metadataStore = transaction.objectStore("metadata");

    dictionaryStore.clear();

    for (const [simplified, entries] of Object.entries(dataset.simplified_index)) {
        dictionaryStore.put({simplified, entries});
    }

    metadataStore.put({key: "dictionaryVersion", value: dataset.metadata.version});

    await transaction.done;

    db.close();
}

export const getDictionaryEntries = async (simplified) => {
    const db = await openDictionaryDB();

    const record = await db.get("dictionary", simplified);

    db.close();

    return record?.entries ?? [];
}

export const getInstalledDictionaryVersion = async () => {
    const db = await openDictionaryDB();

    const record = await db.get("metadata", "dictionaryVersion");

    db.close();

    return record?.value ?? null;
}