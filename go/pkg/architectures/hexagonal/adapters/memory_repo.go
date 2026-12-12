package adapters

import (
	"context"
	"sync"

	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/domain"
	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/ports"
)

type InMemoryAccountRepository struct {
	mu       sync.RWMutex
	accounts map[string]*domain.Account
}

var _ ports.AccountRepository = (*InMemoryAccountRepository)(nil)

func NewInMemoryAccountRepository() *InMemoryAccountRepository {
	return &InMemoryAccountRepository{
		accounts: make(map[string]*domain.Account),
	}
}

func (r *InMemoryAccountRepository) FindByID(_ context.Context, id string) (*domain.Account, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()

	acc, exists := r.accounts[id]
	if !exists {
		return nil, domain.ErrAccountNotFound
	}

	accCopy := *acc
	return &accCopy, nil
}

func (r *InMemoryAccountRepository) Save(_ context.Context, account *domain.Account) error {
	r.mu.Lock()
	defer r.mu.Unlock()

	if account == nil || account.ID == "" {
		return domain.ErrInvalidAccount
	}

	accCopy := *account
	r.accounts[account.ID] = &accCopy
	return nil
}
