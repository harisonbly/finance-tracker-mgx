import { Transaction, TransactionType } from '@/types/finance';

export const formatCurrency = (amount: number): string => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
};

export const getStorageKey = (userId: string, key: string): string => {
  return `finance_${userId}_${key}`;
};

export const getTransactions = (userId: string): Transaction[] => {
  const key = getStorageKey(userId, 'transactions');
  const stored = localStorage.getItem(key);
  return stored ? JSON.parse(stored) : [];
};

export const saveTransactions = (userId: string, transactions: Transaction[]): void => {
  const key = getStorageKey(userId, 'transactions');
  localStorage.setItem(key, JSON.stringify(transactions));
};

export const addTransaction = (userId: string, transaction: Omit<Transaction, 'id'>): Transaction => {
  const transactions = getTransactions(userId);
  const newTransaction: Transaction = {
    ...transaction,
    id: Date.now().toString(),
  };
  
  transactions.push(newTransaction);
  saveTransactions(userId, transactions);
  return newTransaction;
};

export const deleteTransaction = (userId: string, id: string): void => {
  const transactions = getTransactions(userId);
  const filtered = transactions.filter(t => t.id !== id);
  saveTransactions(userId, filtered);
};

export const getBalance = (userId: string): number => {
  const transactions = getTransactions(userId);
  return transactions.reduce((sum, transaction) => {
    return transaction.type === TransactionType.INCOME 
      ? sum + transaction.amount 
      : sum - transaction.amount;
  }, 0);
};

export const getTotalIncome = (userId: string): number => {
  const transactions = getTransactions(userId);
  return transactions
    .filter(t => t.type === TransactionType.INCOME)
    .reduce((sum, t) => sum + t.amount, 0);
};

export const getTotalExpenses = (userId: string): number => {
  const transactions = getTransactions(userId);
  return transactions
    .filter(t => t.type === TransactionType.EXPENSE)
    .reduce((sum, t) => sum + t.amount, 0);
};
