package ports

import (
	"context"

	"pattern/pkg/architectures/hexagonal/domain"
)

type AccountRepository interface {
	FindByID(ctx context.Context, id string) (*domain.Account, error)
	Save(ctx context.Context, account *domain.Account) error
}
