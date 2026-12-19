package domain

import (
	"errors"
	"fmt"
)

var (
	ErrInvalidAmount     = errors.New("amount must be greater than zero")
	ErrInsufficientFunds = errors.New("insufficient funds")
	ErrAccountNotFound   = errors.New("account not found")
	ErrInvalidAccount    = errors.New("invalid account details")
)

type Account struct {
	ID      string
	Owner   string
	Balance float64
}

func NewAccount(id, owner string, initialBalance float64) (*Account, error) {
	if id == "" || owner == "" {
		return nil, ErrInvalidAccount
	}
	if initialBalance < 0 {
		return nil, fmt.Errorf("%w: balance cannot be negative", ErrInvalidAmount)
	}
	return &Account{
		ID:      id,
		Owner:   owner,
		Balance: initialBalance,
	}, nil
}

func (a *Account) Deposit(amount float64) error {
	if amount <= 0 {
		return ErrInvalidAmount
	}
	a.Balance += amount
	return nil
}

func (a *Account) Withdraw(amount float64) error {
	if amount <= 0 {
		return ErrInvalidAmount
	}
	if a.Balance < amount {
		return ErrInsufficientFunds
	}
	a.Balance -= amount
	return nil
}
