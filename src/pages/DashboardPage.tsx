import React from 'react';
import Header from '@/components/Header';
import Dashboard from '@/components/Dashboard';
import TransactionForm from '@/components/TransactionForm';
import TransactionList from '@/components/TransactionList';

export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="space-y-8">
          <Dashboard />
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-1">
              <TransactionForm />
            </div>
            <div className="lg:col-span-2">
              <TransactionList />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
